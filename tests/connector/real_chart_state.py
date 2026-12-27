"""get_chart_state against the rendered page, in a real browser. Not part of unittest discover: it needs Market Desk running
and Playwright. Read-only (chart_picture.decide: every save is answered locally, no other site). Holds no data.

    <pictures python> tests/connector/real_chart_state.py
    MDC_APP_URL   the app (default http://127.0.0.1:8765)        MD_SYM   the market (default EURUSD)
    PLAYWRIGHT_BROWSERS_PATH, MDC_PICTURE_CHANNEL  as for chart pictures
    MD_PW_PATH    a folder holding another "playwright" package to use instead

With live prices, a tick between the two reads can change the last price; run it while the market is closed or rerun."""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CONNECTOR = os.path.abspath(os.path.join(HERE, "..", "..", "connector"))
if os.environ.get("MD_PW_PATH"):
    sys.path.insert(0, os.environ["MD_PW_PATH"])
sys.path.insert(0, CONNECTOR)
import chart_picture as R  # noqa: E402

APP = os.environ.get("MDC_APP_URL", "http://127.0.0.1:8765").rstrip("/")
SYM = os.environ.get("MD_SYM", "EURUSD")
CHANNEL = os.environ.get("MDC_PICTURE_CHANNEL", "")

DOM_JS = r"""ids=>{const {EX,DRW,EC,nyToday}=mdState();
  const tx=e=>{const w=document.createTreeWalker(e,NodeFilter.SHOW_TEXT),L=[];while(w.nextNode()){const t=w.currentNode.textContent.trim();if(t)L.push(t)}return L.join(" ")};
  const q=s=>Array.from(document.querySelectorAll(s)),boxes={},N=q(".exov rect, .exov text");
  for(let i=0;i<N.length-1;i++){const e=N[i];if(e.tagName==="rect"&&e.hasAttribute("stroke")&&N[i+1].tagName==="text"){const y=+e.getAttribute("y"),h=+e.getAttribute("height");
    boxes[N[i+1].textContent]=[EX.series.coordinateToPrice(y),EX.series.coordinateToPrice(y+h)]}}
  const H=DRW.hosts.ex,tags={};for(const id of ids){drwSel(H,id);tags[id]=Array.from(H.svg.querySelectorAll("text"),t=>t.textContent)}drwSel(H,null);
  return{mc:Object.fromEntries(q("#mxMcB dl>div").map(d=>[d.querySelector("dt").textContent,d.querySelector("dd").textContent])),
    price:(document.querySelector("#mxMcB .mxp b")||{}).textContent||null,
    rules:q(".mzl .mzr").map(r=>[r.querySelector("span").textContent,r.querySelector("small").textContent]),
    focus:q(".mzf").map(r=>[tx(r.querySelector(".mzfa")),tx(r.querySelector(".mzfc"))]),
    table:Object.fromEntries(q(".extbl>div").map(r=>[r.querySelector("span").textContent,r.querySelector("b").textContent])),
    calendar_ok:!!EC.news&&!EC.err&&!!EC.last&&EC.last>=nyToday(),boxes,tags,best:EX.pk&&EX.pk.z&&EX.pk.z.n,last:EX.bars[EX.bars.length-1].close}}"""


def main():
    cmd = [sys.executable, os.path.join(CONNECTOR, "chart_picture.py"), "--sym", SYM, "--tf", "m15", "--state", "--app", APP]
    if CHANNEL:
        cmd += ["--channel", CHANNEL]
    env = dict(os.environ)
    if env.get("MD_PW_PATH"):
        env["PYTHONPATH"] = env["MD_PW_PATH"]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=120, env=env)
    ans = json.loads((p.stdout or "{}").strip().splitlines()[-1])
    if not ans.get("ok"):
        sys.exit("state: %s" % (ans.get("error") or p.stderr[-300:]))
    st = ans["state"]

    from playwright.sync_api import sync_playwright

    def route(r):
        what = R.decide(r.request.method, r.request.url, APP)
        if what == "pass":
            r.continue_()
        elif what == "fake":
            r.fulfill(status=200, content_type="application/json", body='{"ok":true}')
        else:
            r.abort()

    view = {"sfpView": "exec", "sfpExSym": SYM, "sfpExTf": "m15", "sfpExFibMig": "1"}
    with sync_playwright() as pw:
        br = pw.chromium.launch(**dict({"headless": True}, **({"channel": CHANNEL} if CHANNEL else {})))
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, service_workers="block")
        ctx.route("**/*", route)
        ctx.add_init_script("(()=>{const v=%s;for(const k in v)localStorage.setItem(k,v[k])})()" % json.dumps(view))
        pg = ctx.new_page()
        pg.goto(APP + "/")
        pg.wait_for_function("()=>typeof mdState==='function'&&mdState().EX.bars.length>0&&mdState().WZ.dl&&!mdState().EC.loading")
        pg.wait_for_timeout(3000)
        dom = pg.evaluate(DOM_JS, [x["id"] for x in st["positions"]])
        br.close()

    res = []

    def cmp(name, got, want):
        res.append(("SKIP" if got in (None, {}, []) and want in (None, {}, []) else "PASS" if got == want else "FAIL", name, got, want))

    dec = "%%.%df" % st["decimals"]
    mc = dict(st["market_context"]["values"], **{"Weekly profile": st["week"]["profile"]})
    cmp("Market Context rows", mc, dom["mc"])
    cmp("Market Context price", st["market_context"]["price"], dom["price"])
    cmp("calendar ok", st["calendar"]["warning"] is None, dom["calendar_ok"])
    # without a good calendar the tool marks the news rules "not checked"; only the others are the page's text
    skip = set() if dom["calendar_ok"] else {r[1] for r in st["session_rules"]["rules"] if r[2].startswith("News calendar not available")}
    cmp("session rules", [[r[1], r[2]] for r in st["session_rules"]["rules"] if r[1] not in skip], [r for r in dom["rules"] if r[0] not in skip])
    cmp("Today's Focus", [[r["market"], r["today"]] for r in st["todays_focus"]["rows"]], dom["focus"])
    cmp("range table", st["ict"]["range_table"], dom["table"])
    for n in ("CBDR", "ASIA"):
        lv = next((x for x in st["ict"]["levels"] if x["kind"] == "range" and x["name"] == n and x["on"]), None)
        if lv:
            cmp(n + " high/low", [dec % lv["high"], dec % lv["low"]], [dec % v for v in dom["boxes"].get(n, [])])
    for x in st["positions"]:
        cmp("position %s chart labels" % x["id"], [t for t in x["chart_labels"] if t in dom["tags"][x["id"]]], x["chart_labels"])
        if x["outcome"] == "Closed by you":
            cmp("position %s manual exit has no time" % x["id"], x["outcome_time"] is None, True)
    cmp("highlighted rule zone", st["rule_zones"].get("highlighted"), dom["best"])
    cmp("last price", dec % st["last"]["close"], dec % dom["last"])
    cmp("nothing unreadable", st.get("could_not_read") or False, False)
    for r in res:
        print(r[0], r[1], "" if r[0] != "FAIL" else (r[2], r[3]))
    if st["calendar"]["warning"]:
        print("note:", st["calendar"]["warning"], "| head:", st["session_rules"]["head"], "|",
              [r for r in st["session_rules"]["rules"] if r[0] == "n"])
    bad = sum(r[0] == "FAIL" for r in res)
    print("%d checks, %d failed" % (len(res), bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

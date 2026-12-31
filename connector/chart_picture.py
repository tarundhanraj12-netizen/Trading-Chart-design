#!/usr/bin/env python3
"""Market Desk chart picture (24 Dec 2026, CP1): a picture of Market Desk's own Chart tab for one market and timeframe,
with everything the chart draws on it (your rectangles and lines, watch zones, ICT, sessions, positions).

The Claude connector (market_desk_mcp.py) runs this in its own Python, the one that has Playwright and a headless Chromium
(set up once by setup_chart_pictures.sh), so the connector itself stays standard Python only.

    python chart_picture.py --sym XAUUSD --tf m15 --out /tmp/gold.png [--drawing dG] [--app http://127.0.0.1:8765]
    python chart_picture.py --sym XAUUSD --tf m15 --state          what that chart shows, as JSON (no picture)

It opens the app that already runs on this machine (mac-app/server.py on 127.0.0.1:8765) in a fresh, empty browser profile
and is strictly read-only:
  - every request that would save something (/api/set, /api/delete, /api/fs/writeFile, /api/fs/mkdir) is answered "done"
    here and never reaches the app, so the journal, the backups, zones.json and the app's settings stay exactly as they were;
  - only Market Desk's own address is reachable; any other site is blocked;
  - the chart's view (tab, market, timeframe, closed side panels) is set in this throw-away profile's local storage, which
    is deleted when the browser closes, so the app open in your own window doesn't change either.
Prints one line of JSON: {"ok": true, "file": ..., "symbol": ..., "timeframe": ...} (with --state: {"ok": true, "state": {...}})
or {"ok": false, "error": ...}.
"""
import argparse, json, os, sys
from urllib.parse import urlsplit

TFS = ("m1", "m5", "m15", "h1", "h4", "d1", "w1", "mo1")
WRITES = ("/api/set", "/api/delete", "/api/fs/writeFile", "/api/fs/mkdir")
READS = ("/api/fs/readFile", "/api/fs/exists")      # POST requests that only read
STYLE = ".expsb,.exhint,.exrail{display:none!important}"   # the Auto button, hints and the drawing tools aren't part of the picture


def decide(method, url, origin):
    """What the picture's browser does with one request: "pass" (a read from Market Desk), "fake" (a save, answered "done"
    without reaching the app), "abort-write" (any other non-read to the app) or "abort" (another site)."""
    u = urlsplit(url)
    if u.scheme in ("data", "blob"):
        return "pass"
    if "%s://%s" % (u.scheme, u.netloc) != origin:
        return "abort"
    if method in ("GET", "HEAD") or (method == "POST" and u.path in READS):
        return "pass"
    return "fake" if method == "POST" and u.path in WRITES else "abort-write"

# Chart state (CA1): read from the page by the app's own functions and globals, never re-computed. It writes nothing; ICT's
# item switches are turned on in memory for one synchronous call, to get every level with its own on/off flag, then put back.
# Levels come from the app's own overlay code given a plain price scale (x = time, y = -price * K) in place of the screen's.
STATE_JS = r"""async sym => {
  if(typeof mdState!=="function")throw new Error("this Market Desk is older than get_chart_state: update the app");
  const {EX,EX_TF,DK,DRW,DT,DK_KIND,EC,WZ,EXD,EXIC,EXLAY,ICTO,nyToday,weekOf,plans,assetsAll,exMcRows,dkR,dkLots,mdAlerts}=mdState();
  const sleep=ms=>new Promise(r=>setTimeout(r,ms)),today=nyToday(),wk=weekOf(today),P=plans(wk),p=P[sym]||{},errors=[];
  const part=(name,fn,dflt)=>{try{return fn()}catch(e){errors.push(name+": "+String(e&&e.message||e).slice(0,200));return dflt}};
  const starred=assetsAll().filter(a=>P[a]&&P[a].star),need=Array.from(new Set([sym].concat(starred)));
  if(!EC.news&&!EC.loading)part("calendar",()=>{ecLoad(false)});
  for(let i=0;i<100;i++){
    for(const a of need)part("prices",()=>exData(a));
    if(WZ.dl&&!EC.loading&&need.every(a=>DK.data[a]||EXD[a]===false))break;
    await sleep(100)}
  if(!WZ.dl)errors.push("drawings: the journal's drawings hadn't loaded");
  const D=DK.data[sym],dec=D&&D.dec!=null?D.dec:2,b=EX.bars,last=b[b.length-1],tfSec=EX_TF[EX.tf][1],rn=v=>v==null||!isFinite(v)?null:+Number(v).toFixed(dec);
  const K=1e7,PX=t=>t,PY=v=>-v*K,pr=y=>rn(-y/K);
  const C={W:1e12,H:1000,bars:b,sym,tfSec,dec,X:PX,Y:PY};
  const nodes=s=>{const g=document.createElementNS("http://www.w3.org/2000/svg","svg");g.innerHTML=s;return Array.from(g.querySelectorAll("rect,line,text"))};
  const out={symbol:sym,timeframe:EX.tf,decimals:dec,today,week_of:wk,
    last:{time:last.time,open:rn(last.open),high:rn(last.high),low:rn(last.low),close:rn(last.close)}};
  out.week=part("week plan",()=>({bias:p.bias==="long"||p.bias==="short"||p.bias==="wait"?p.bias:null,profile:mdFlow(sym)[1].sub,starred:!!p.star}),null);
  out.market_context=part("market context",()=>{const o=exMcVals(sym);return{price:o.r&&o.r.ps||null,change:o.r&&o.r.cs||null,values:Object.fromEntries(exMcRows(o).map(r=>[r[0],r[1]]))}},null);
  /* the news calendar: without a good file that reaches today, "no NFP / no holiday / no news" would be a guess */
  const calOk=!!EC.news&&!EC.err&&!!EC.last&&EC.last>=today;
  const calWarn=calOk?null:"The news calendar "+(!EC.news?"isn't loaded":EC.err?"couldn't be read":EC.last?"file ends on "+EC.last+", before today":"file has no events")+": news is NOT checked.";
  out.calendar={calendar_loaded:!!EC.news&&!EC.err,calendar_error:EC.err||null,calendar_file_ends:EC.last||null,warning:calWarn};
  const NEWS_RULES=["FOMC whipsaw","Ahead of NFP","Holiday / long weekend","News in London","Multiple news drivers"];
  out.session_rules=part("session rules",()=>{if(!D)return null;
    const R=exRules(sym,D,EC.news,today).map(r=>!calOk&&r[0]!=="h"&&NEWS_RULES.indexOf(r[1])>=0?["n",r[1],"News calendar not available: not checked"]:r),g=exSugg(R),note=calOk?"":" News rules are not checked.";
    return{rules:R.map(r=>[r[0],r[1],r[2]]),suggested:g.ny?"New York":"London",head:g.head+(calOk?"":" (price rules only: news not checked)"),why:g.why+note,
      calendar_loaded:!!EC.news&&!EC.err,warning:calWarn}},null);
  out.todays_focus=part("today's focus",()=>{const T=document.createElement("template");T.innerHTML=exTfHtml(slActiveHtml(wk));
    const tx=e=>{const w=document.createTreeWalker(e,NodeFilter.SHOW_TEXT),L=[];while(w.nextNode()){const t=w.currentNode.textContent.trim();if(t)L.push(t)}return L.join(" ")};
    return{rows:Array.from(T.content.querySelectorAll(".mzf"),r=>({market:tx(r.querySelector(".mzfa")),today:tx(r.querySelector(".mzfc"))})),
      notes:Array.from(T.content.querySelectorAll("p.mzn:not(.mzrp)"),tx),warning:calWarn}},null);
  out.ict=part("ICT",()=>{const set=Object.assign({},ICTO),keys=EXIC.map(x=>x[0]);let s="",tbl="";
    try{for(const k of keys)ICTO[k]=true;s=ictSvg(C);tbl=C.tbl}finally{Object.assign(ICTO,set)}
    const N=nodes(s),levels=[],line={"00:00":["Midnight open",null],"08:30":["08:30 open","nyopp"],"09:30":["09:30 open","eopp"],"01:30":["13:30 open","aftpp"],"W.O.":["Weekly open","wo"],"M.O.":["Monthly open","mo"]};
    let box=null;
    for(let i=0;i<N.length;i++){const e=N[i],a=k=>+e.getAttribute(k),nx=N[i+1];
      if(e.tagName==="rect"&&e.hasAttribute("stroke")&&nx&&nx.tagName==="text"){const hi=pr(a("y")),lo=pr(a("y")+a("height"));box={name:nx.textContent,high:hi,low:lo,from:a("x"),to:a("x")+a("width")};
        levels.push(Object.assign({kind:"range",on:!!set[box.name.toLowerCase()]},box))}
      else if(e.tagName==="line"&&a("y1")===a("y2")){
        if(e.getAttribute("stroke-dasharray")==="1 3"&&nx&&nx.tagName==="text"){const n=line[nx.textContent.trim()];if(n)levels.push({kind:"open",name:n[0],price:pr(a("y1")),from:a("x1"),on:n[1]?!!set[n[1]]:true})}
        else if(box&&!e.hasAttribute("stroke-dasharray")){const v=-a("y1")/K,r=box.high-box.low,k=v>box.high?(v-box.high)/r:-(box.low-v)/r;
          levels.push({kind:"sd",name:box.name+" SD "+(Math.round(k*2)/2),price:rn(v),from:a("x1"),to:a("x2"),on:!!(set.sd&&set[box.name.toLowerCase()])})}}}
    const t=document.createElement("div");t.innerHTML=tbl;
    return{shown:!!EXLAY.ict&&tfSec<=1860,drawn_on_this_timeframe:tfSec<=1860,layer_on:!!EXLAY.ict,items_on:set,levels,
      range_table:set.tbl?Object.fromEntries(Array.from(t.children,r=>[r.querySelector("span").textContent,r.querySelector("b").textContent])):{}}},null);
  out.rule_zones=part("zones from your rules",()=>{const bias=p.bias;if(!(tfSec<=1860&&(bias==="long"||bias==="short")))return{shown:false,zones:[],why:tfSec>1860?"drawn on 30 min and below":"needs your weekly bias (long or short)"};
    wlSvg(C,bias);const pk=exPick(C);return{shown:!!EXLAY.zones,highlighted:pk&&pk.z?pk.z.n:null,zones:C.zones.map(z=>({name:z.n,low:rn(z.a),high:rn(z.z)}))}},null);
  out.drawings_hidden=!!DRW.hide;
  out.drawings=part("drawings",()=>Object.values(DK.drw).filter(d=>d.sym===sym&&DT[d.type]).map(d=>part("drawing "+d.id,()=>{
    const o={id:d.id,type:d.type,type_name:DT[d.type][0],label:d.txt!=null?d.txt:d.text||"",hidden:!!d.hid,locked:!!d.lock};
    if(Array.isArray(d.tfs)&&d.tfs.length){o.only_on_timeframes=d.tfs;o.on_this_timeframe=d.tfs.indexOf(EX.tf)>=0}
    if(d.type==="hline")o.price=rn(d.p);
    else{for(const k of ["t1","t2"])if(typeof d[k]==="number")o[k]=d[k];for(const k of ["p1","p2"])if(typeof d[k]==="number")o[k]=rn(d[k]);
      if(d.type==="hray")o.price=rn(d.p1);
      if(d.type==="channel")o.parallel={p1:rn(d.p1+(d.off||0)),p2:rn(d.p2+(d.off||0))};
      if(d.type==="fib")o.levels=drwFibLv(d).map(l=>({level:l[0],price:rn(d.p2+(d.p1-d.p2)*l[0])}))}
    return o},null)).filter(Boolean),null);
  out.positions_layer_on=!!EXLAY.pos;
  out.positions=part("positions",()=>Object.values(DK.pos).filter(t=>t.sym===sym).map(t=>part("position "+t.id,()=>{const o=dkOutcome(t);
    const labels=nodes(drwPosSvg({sel:t.id,ink:"#fff",bg:"#000"},{s:60,sym,X:PX,Y:PY},t)).filter(e=>e.tagName==="text").map(e=>e.textContent);
    return{id:t.id,side:t.dir>0?"long":"short",time:t.t,entry:rn(t.entry),stop:rn(t.sl),target:rn(t.tp),outcome:DK_KIND[o.kind][0],
      outcome_time:o.kind==="open"||o.kind==="manual"||o.t===t.t?null:o.t,   /* a manual exit has no time: the app's t+4h is a placeholder */
      r:+o.R.toFixed(2),r_text:dkR(o.R),lots:+dkLots(t).toFixed(2),chart_labels:labels,locked:!!t.lock,hidden:!!t.hid}},null)).filter(Boolean),null);
  out.alerts=part("alerts",()=>mdAlerts().filter(a=>a.sym===sym).map(a=>({id:a.id,price:rn(+a.price),label:a.label||"",drawing_id:a.did||null})),null);
  if(errors.length)out.could_not_read=errors;
  return out}"""


def say(**k):
    print(json.dumps(k, ensure_ascii=False), flush=True)
    return 0 if k.get("ok") else 1


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--sym", required=True)
    ap.add_argument("--tf", required=True, choices=TFS)
    ap.add_argument("--out", default="")
    ap.add_argument("--state", action="store_true")
    ap.add_argument("--drawing", default="")
    ap.add_argument("--app", default=os.environ.get("MDC_APP_URL", "http://127.0.0.1:8765"))
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=760)
    ap.add_argument("--timeout", type=float, default=40)
    ap.add_argument("--channel", default=os.environ.get("MDC_PICTURE_CHANNEL", ""))   # "chrome" uses the installed Google Chrome
    a = ap.parse_args(argv)
    if not (a.state or a.out):
        ap.error("--out or --state is needed")
    try:
        from playwright.sync_api import sync_playwright, Error as PwError, TimeoutError as PwTimeout
    except ImportError:
        return say(ok=False, error="Playwright isn't installed for chart pictures (run setup_chart_pictures.sh)")

    app = a.app.rstrip("/")
    origin = "%s://%s" % (urlsplit(app).scheme, urlsplit(app).netloc)
    blocked = {"writes": 0, "other_sites": 0}

    def route(r):
        what = decide(r.request.method, r.request.url, origin)
        if what == "pass":
            return r.continue_()
        if what == "fake":                                       # a save: answered here, never sent to the app
            blocked["writes"] += 1
            return r.fulfill(status=200, content_type="application/json", body='{"ok":true}')
        blocked["writes" if what == "abort-write" else "other_sites"] += 1
        return r.abort()

    view = {"sfpView": "exec", "sfpExSym": a.sym, "sfpExTf": a.tf, "sfpExSide": "", "sfpExL": "", "sfpExB": ""}
    if a.state:                                              # nothing to frame: the panels stay as they open
        view = {k: view[k] for k in ("sfpView", "sfpExSym", "sfpExTf")}
    init = ("(()=>{try{const v=%s;for(const k in v)localStorage.setItem(k,v[k]);"
            "localStorage.setItem('sfpExFibMig','1')}catch(e){}})()" % json.dumps(view))
    shot = None
    try:
        with sync_playwright() as pw:
            kw = {"headless": True, "args": ["--disable-gpu", "--no-first-run", "--disable-extensions"]}
            if a.channel:
                kw["channel"] = a.channel
            br = pw.chromium.launch(**kw)
            try:
                ctx = br.new_context(viewport={"width": a.width, "height": a.height}, device_scale_factor=1.5,
                                     color_scheme="dark", service_workers="block",
                                     extra_http_headers={"X-MD-Reader": "picture"})   # DH1: not the chart he is looking at
                ctx.route("**/*", route)
                ctx.add_init_script(init)
                pg = ctx.new_page()
                pg.set_default_timeout(a.timeout * 1000)
                try:
                    pg.goto(app + "/", wait_until="domcontentloaded")
                except PwError:
                    return say(ok=False, error="Market Desk isn't running at %s, so there's no chart to picture" % app)
                if not a.state:
                    pg.add_style_tag(content=STYLE)
                # the app's script sits in a { } block, so EX and S are reached through its mdProbe(), not as globals
                # ready when the Chart tab shows this market's candles, or says why it can't (no prices, no 1m file...)
                try:
                    state = pg.wait_for_function(
                        """sym => {try{const {S,EX}=mdProbe();if(!EX.box)return false;
                            if(S.view==='exec'&&EX.sym===sym&&EX.bars&&EX.bars.length)return {ok:true};
                            const e=EX.box.querySelector('.exempty');
                            if(e&&!e.hidden&&e.textContent&&!/Loading/.test(e.textContent))return {ok:false,why:e.textContent};
                            if(S.view==='exec'&&EX.sym&&EX.sym!==sym)return {ok:false,why:'the chart opened '+EX.sym+' instead'};
                            return false}catch(x){return false}}""", arg=a.sym).json_value()
                except PwTimeout:
                    return say(ok=False, error="Market Desk's chart for %s didn't finish loading within %d seconds" % (a.sym, a.timeout))
                if not state.get("ok"):
                    return say(ok=False, error="no chart for %s: %s" % (a.sym, " ".join(str(state.get("why") or "").split())[:300]))
                if a.state:
                    pg.wait_for_timeout(1500)
                    st = pg.evaluate(STATE_JS, a.sym)
                    return say(ok=True, state=st, saves_blocked=blocked["writes"], other_sites_blocked=blocked["other_sites"])
                pg.evaluate("()=>{try{exFocus(true)}catch(e){}}")       # Focus Mode: the chart takes the whole window
                if a.drawing:
                    pg.evaluate("id=>{try{exDrwJump(id)}catch(e){}}", a.drawing)
                # let the overlays (zones, ICT, sessions, drawings) and the live price settle, then two quiet frames
                pg.wait_for_timeout(1500)
                pg.evaluate("()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok)))")
                info = pg.evaluate("()=>{const {EX}=mdProbe();return{sym:EX.sym,tf:EX.tf,bars:EX.bars.length,"
                                   "last:EX.bars.length?EX.bars[EX.bars.length-1].time:null}}")
                box = pg.locator(".exbox").first
                shot = box.screenshot(path=a.out, type="png", animations="disabled")
            finally:
                br.close()
    except PwError as e:
        msg = str(e).splitlines()[0][:300]
        if "Executable doesn't exist" in msg or "browserType.launch" in msg:
            msg = "the headless browser for chart pictures isn't installed (run setup_chart_pictures.sh): " + msg
        return say(ok=False, error=msg)
    if not shot:
        return say(ok=False, error="the picture came out empty")
    return say(ok=True, file=a.out, symbol=info["sym"], timeframe=info["tf"], candles=info["bars"], last_candle=info["last"],
               saves_blocked=blocked["writes"], other_sites_blocked=blocked["other_sites"])


if __name__ == "__main__":
    sys.exit(main())

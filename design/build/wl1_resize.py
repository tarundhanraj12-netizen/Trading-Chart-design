#!/usr/bin/env python3
"""WL1: the Markets column is resizable and collapsible by drag (Chart, Week, Calendar).

Changes: a drag handle on the column's edge (one shared width, localStorage sfpWlW; below 60 px the column hides completely;
double-click restores), rows hide columns when narrow and add the absolute change from 320 px (from the prices the row already has),
elLayout takes the chosen width. Does not change: trading logic, chart engine, drawings, stored data, the existing collapse buttons,
or anything at all while sfpWlW is unset (the default render is unchanged).

usage: wl1_resize.py [app/market-desk.html]
"""
import hashlib, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
APP = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else HERE.parent.parent / "app" / "market-desk.html")
s = APP.read_text(encoding="utf-8")
if "MARKET DESK WL1" in s:
    sys.exit("WL1 is already applied; refusing to run twice")

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit("expected %d of %r, found %d" % (count, old[:90], n))
    s = s.replace(old, new)

css = (HERE / "wl1_resize.css").read_text(encoding="utf-8")
js = (HERE / "wl1_resize.js").read_text(encoding="utf-8")
rep("\n</style>\n</head>", "\n" + css + "</style>\n</head>")
rep("t.value=\"\";wlRefresh()}});\n/* END MARKET DESK M38 */\n", "t.value=\"\";wlRefresh()}});\n/* END MARKET DESK M38 */\n" + js)
# follow every render and the Calendar's own repaint
rep('if(S.view==="plan")wtMount();\n', 'if(S.view==="plan")wtMount();wl1Sync();/* MARKET DESK WL1 */\n')
rep("main.innerHTML=ecHtml();elMount();elFocusBack(f)}", "main.innerHTML=ecHtml();elMount();elFocusBack(f);if(!WL1.drag)wl1Later()}")
# Calendar: the chosen width enters the layout sums
rep("lc=big?280:236,rc=big?300:256,lcs=56,", "lc0=big?280:236,rc=big?300:256,lcs=WL1.w===0&&!narrow?0:56,")
rep("const cw=(l,r)=>mw-pad-", "const lc=wl1CalW(lc0,mw-pad-(U.rc?rc:rcs)-2*g-560);\n  const cw=(l,r)=>mw-pad-")
# rows: the absolute change (price minus the previous close the percentage already uses)
rep("cs=c==null||!isFinite(c)?\"\":(c<0?\"−\":\"+\")+Math.abs(c).toFixed(2)+\"%\";\n  return{a,p,c,bias,ps,cs,",
    "cs=c==null||!isFinite(c)?\"\":(c<0?\"−\":\"+\")+Math.abs(c).toFixed(2)+\"%\",ds=wl1Abs()?wl1Diff(p,c,dec):\"\";\n  return{a,p,c,bias,ps,cs,ds,")
rep('cs=c==null||!isFinite(c)?"":(c<0?"\\u2212":"+")+Math.abs(c).toFixed(2)+"%";\n',
    'cs=c==null||!isFinite(c)?"":(c<0?"\\u2212":"+")+Math.abs(c).toFixed(2)+"%",ds=wl1Abs()?wl1Diff(p,c,dec):"";\n')
i = s.index("function pvRow(a){"); j = s.index("function pvRowsHtml()", i)
part = s[i:j]
if part.count("return{a,p,") != 1:
    sys.exit("pvRow return not found once")
s = s[:i] + part.replace("return{a,p,", "return{ds,a,p,") + s[j:]
rep("function mdWlRow(a,P){", "function wl1Diff(p,c,dec){if(p==null||c==null||!isFinite(p)||!isFinite(c))return\"\";const v=p-p/(1+c/100);return(c<0?\"\\u2212\":\"+\")+Math.abs(v).toLocaleString(\"en-US\",{minimumFractionDigits:dec,maximumFractionDigits:dec})}\nfunction mdWlRow(a,P){")
rep("""return'<button type="button" class="mkr'+(on?" on":"")+'" data-exsym="'+esc(a)+'" data-mk="'+esc(a)+'" title="'+esc(tip)+'" aria-label="'+esc(tip)+'"'""",
    """const x=wl1Abs();return'<button type="button" class="mkr'+(on?" on":"")+(x?" mkx":"")+'" data-exsym="'+esc(a)+'" data-mk="'+esc(a)+'" title="'+esc(tip)+'" aria-label="'+esc(tip)+'"'""")
rep("""esc(r.ps)+'</span><span class="mkq '+r.cc+'">'+esc(r.cs)+'</span></button>'}
function wlMatch""", """esc(r.ps)+'</span>'+(x?'<span class="mka '+r.cc+'">'+esc(r.ds||"")+'</span>':"")+'<span class="mkq '+r.cc+'">'+esc(r.cs)+'</span></button>'}
function wlMatch""")
rep('const c="mkq "+r.cc;if(q.className!==c)q.className=c}', 'const c="mkq "+r.cc;if(q.className!==c)q.className=c}const m=e.querySelector(".mka");if(m){if(m.textContent!==(r.ds||""))m.textContent=r.ds||"";m.className="mka "+r.cc}')

APP.write_text(s, encoding="utf-8")
print("WL1 applied:", APP)
print("SHA-256", hashlib.sha256(APP.read_bytes()).hexdigest())

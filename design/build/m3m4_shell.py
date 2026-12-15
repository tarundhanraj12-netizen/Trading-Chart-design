"""M3+M4 (F2): Market Desk app shell. Applies to app/market-desk.html only (refuses to run twice).
M3  top bar replaces the sidebar navigation: brand "Market Desk", the 9 existing tabs (same data-view-go ids,
    same click handler), feed status pill (read-only view of the existing LV state) and New York time.
    The Ask Claude (.aitoggle, data-act="ai") and Month (.mcal, data-act="showcal") buttons move from the sidebar
    nav into the top bar unchanged; Month stays visible only in the phone layout (<= 860 px), as before.
M4  the sidebar becomes the left column holding exactly the sidebar's other contents (U6): month calendar,
    month stats, the green/red note, the chart folder and Back up now. On the Chart tab the calendar stays folded
    as today. The nav-collapse button is removed (left-column collapse is U11/M6); shell.navc is forced off,
    the sfpNavC key is left alone (its handler is now unreachable dead code).
    Geometry (DECISIONS T-7, Week board / spec 4): above 860 px the left column is a 212 px CARD with 6 px gutters
    (grid column 224 px = 6 + 212 + 6), radius 10, --card surface, --line border, full height under the top bar.
    Inside the card the board's paddings from design/mockup/gen2.py page_other(): calendar header 12/4/6 px with
    space-between and four 24x24 glyph-only buttons (13 px), title 13 px / 600 nowrap with a min-width:0 + ellipsis
    safety net (600, not the board's default-bold 700: at 700 "September <year>" is up to 1.16 px wider than the
    106 px slot and would be clipped in 13 of 192 months 2020-2035; at 600 none is); days grid 7 x 26 px, padding 0 10, row gap 4; stats 2 x 2, gap 6, padding 12/10/0, 8 px radius
    --soft cells; footer padding 8/12/10, 11 px, top border. The Chart-tab fold loses its own card border inside
    the card. The same 212 + 6 geometry is kept at every width above 860 px (the spec's 1920 values, 286 + 8,
    are not applied here). The main column is 12 px narrower than with the 212 px column of the superseded build.
    .side padding 12/12/16 and gap 12 still apply at <= 860 px (phone layout, unchanged otherwise).
Heights: every full-window height (9 x 100vh) now subtracts the top bar (and the 28 px drag strip in the Mac app,
    which stays above the bar: traffic lights are not moved into the bar until that can be tested on the Mac).
    In the Mac app (.desk) the old paddings for the drag strip (.desk .side/.ai/.main/.dk/.study) are replaced
    by body padding-top 28 px.
Responsive: <= 1320 px the tabs are icon-only (tooltips keep the names) and the subtitle hides; <= 860 px the top
    bar is sticky and compact and the existing phone layout applies.
Superseded: build 056793b9 (never committed) had the 212 px column INCLUDING padding (card 187 px); its calendar
    title overflowed 39 px across the next-month button. Replaced by the T-7 geometry above.
Not changed: chart engine, drawings, data, journal logic, Claude panel, tab contents, data-* hooks, handlers."""
import sys,hashlib
P='app/market-desk.html'; s=open(P).read()
if 'MARKET DESK M3' in s: sys.exit('M3+M4 already applied')
if 'MARKET DESK M1' not in s: sys.exit('M1 must be applied first')
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: sys.exit(f'expected {n} x {a[:80]!r}, found {c}')
    s=s.replace(a,b)

# ---- 1. markup: top bar before the shell
R('<div class="drag"></div>\n<div class="shell" id="shell">','<div class="drag"></div>\n<header class="mdtop" id="mdtop" aria-label="Market Desk"></header>\n<div class="shell" id="shell">')

# ---- 2. heights: 100vh -> full height below the top bar
assert s.count('100vh')==9, s.count('100vh')
s=s.replace('100vh','var(--mdh)')

# ---- 3. left column: 224 px grid column = 6 px gutter + 212 px card + 6 px gutter (T-7); collapse removed
R('.shell{display:grid;grid-template-columns:268px minmax(0,1fr) 390px;height:var(--mdh)}','.shell{display:grid;grid-template-columns:224px minmax(0,1fr) 390px;height:var(--mdh)}')
R('.shell.aihide{grid-template-columns:268px minmax(0,1fr)}','.shell.aihide{grid-template-columns:224px minmax(0,1fr)}')
R('.shell{grid-template-columns:240px minmax(0,1fr)}','.shell{grid-template-columns:224px minmax(0,1fr)}')
R('.shell.dkwide{grid-template-columns:268px minmax(0,1fr)}','.shell.dkwide{grid-template-columns:224px minmax(0,1fr)}')
R('.shell.dkwide{grid-template-columns:240px minmax(0,1fr)}','.shell.dkwide{grid-template-columns:224px minmax(0,1fr)}')
R('shell.classList.toggle("navc",!!S.navC)','shell.classList.toggle("navc",false)')

# ---- 4. sidebar content: brand + nav move to the top bar; the rest stays, in the same order
R('''  const navT='<button type="button" class="navc" data-act="navc" aria-label="'+(S.navC?"Expand":"Collapse")+' navigation" title="'+(S.navC?"Expand":"Collapse")+' navigation">'+(S.navC?"\\u00bb":"\\u00ab")+'</button>';
  return '<div class="brand"><span class="logo"></span><span class="nbt">SFP Journal</span>'+navT+'</div>'+
   '<nav class="nav" aria-label="Views"><span class="navg">Plan</span>'+nb("plan","cal","Week")+nb("charts","grid","Charts")+nb("cal","list","Calendar")+nb("study","study","Studies")+'<span class="navg">Trade</span>'+nb("exec","exec","Chart")+nb("desk","chart","Chart desk")+'<span class="navg">Learn</span>'+nb("week","book","Journal")+nb("review","review","Review")+nb("insights","bars","Insights")+
   '<button type="button" class="aitoggle" data-act="ai" title="Ask Claude">'+ico("spark")+'<span class="nbt">Ask Claude</span></button><button type="button" data-act="showcal" style="display:none" class="mcal">'+ico("cal")+'Month</button></nav>'+
   (S.view==="exec"''','''  return (S.view==="exec"''')

# ---- 5. the top bar (render-time) and its 1-second status/clock tick (read-only)
TOP=r'''
/* ---------- MARKET DESK M3: top bar (replaces the sidebar navigation) ---------- */
const MD_IC={week:'<rect x="2.5" y="3.5" width="11" height="10" rx="1.5"/><path d="M2.5 6.5h11M5.5 2v3M10.5 2v3M5 9.5h6"/>',
 charts:'<rect x="2.5" y="2.5" width="4.5" height="4.5" rx="1"/><rect x="9" y="2.5" width="4.5" height="4.5" rx="1"/><rect x="2.5" y="9" width="4.5" height="4.5" rx="1"/><rect x="9" y="9" width="4.5" height="4.5" rx="1"/>',
 calendar:'<rect x="2.5" y="3.5" width="11" height="10" rx="1.5"/><path d="M2.5 6.5h11M5.5 2v3M10.5 2v3"/><path d="M5 9.2h.01M8 9.2h.01M11 9.2h.01M5 11.5h.01M8 11.5h.01" stroke-width="2"/>',
 studies:'<path d="M8 4.2C6.6 3.2 4.6 2.8 2.5 2.8v9.7c2.1 0 4.1.4 5.5 1.4 1.4-1 3.4-1.4 5.5-1.4V2.8c-2.1 0-4.1.4-5.5 1.4zM8 4.2v9.7"/>',
 chart:'<path d="M2.5 2.5v11h11"/><path d="M4.8 10.2l2.7-3 2 1.8 3.8-4.6"/>',
 desk:'<rect x="1.8" y="2.5" width="12.4" height="8.5" rx="1.3"/><path d="M6 14h4M8 11v3M4.3 8.6l2.3-2.4 1.9 1.4 3.2-3.2"/>',
 journal:'<rect x="3" y="2" width="9.5" height="12" rx="1.3"/><path d="M5.5 5h4.5M5.5 7.8h4.5M5.5 10.6h2.6"/>',
 review:'<path d="M13.2 8a5.2 5.2 0 1 1-1.6-3.8"/><path d="M13.3 2.3v2.6h-2.6"/>',
 insights:'<path d="M3 13.5V9.5M6.5 13.5V5.5M10 13.5V8M13.5 13.5V3"/>',
 clock:'<circle cx="8" cy="8" r="5.8"/><path d="M8 4.8V8l2.3 1.5"/>'};
const mdIc=(n,sz)=>'<svg width="'+(sz||15)+'" height="'+(sz||15)+'" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+MD_IC[n]+'</svg>';
const MD_TABS=[["plan","week","Week"],["charts","charts","Charts"],["cal","calendar","Calendar"],["study","studies","Studies"],["exec","chart","Chart"],["desk","desk","Chart desk"],["week","journal","Journal"],["review","review","Review"],["insights","insights","Insights"]];
function mdNyTime(){try{return new Intl.DateTimeFormat("en-GB",{timeZone:"America/New_York",hour:"2-digit",minute:"2-digit",hourCycle:"h23"}).format(new Date())}catch(e){return""}}
/* status pill: a read-only view of the existing live-feed state (LV). The feed is only read while a chart tab is open. */
function mdFeed(){const charts=S.view==="exec"||S.view==="desk"||S.view==="charts";
  if(S.view==="exec"&&EX.rp)return{c:"rp",t:"Replay",ti:"Replay: live prices paused"};
  if(!charts||LV.first!==1)return{c:"idle",t:"Feed",ti:"Live prices are read while a chart tab is open"};
  return LV.on?{c:"on",t:"Live \u00b7 cTrader",ti:"Live prices, every second"}:{c:"off",t:lvOffTxt().replace("Feed offline","Offline"),ti:"No new prices for 15 seconds. Check the live feed on your Mac."}}
function mdTopHtml(){const f=mdFeed();
  return '<div class="mdbrand"><svg class="mdlogo" width="30" height="30" viewBox="0 0 30 30" aria-hidden="true"><defs><linearGradient id="mdlg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3AA8FF"/><stop offset="1" stop-color="#1663D6"/></linearGradient></defs><path d="M3 24L9.5 6h5L8 24zM12 24L18.5 6h5L17 24z" fill="url(#mdlg)"/><path d="M21 24l4.5-12.5L28 24z" fill="#229AFA" opacity=".55"/></svg>'+
   '<span class="mdname"><b>Market Desk</b><span>Trading Operating Environment</span></span></div>'+
   '<nav class="mdnav" aria-label="Views">'+MD_TABS.map(([v,i,t])=>'<button type="button" data-view-go="'+v+'" class="'+(S.view===v?"on":"")+'" title="'+t+'"'+(S.view===v?' aria-current="page"':'')+'>'+mdIc(i)+'<span class="mdtl">'+t+'</span></button>').join("")+'</nav>'+
   '<div class="mdright"><button type="button" class="aitoggle" data-act="ai" title="Ask Claude">'+ico("spark")+'<span>Ask Claude</span></button><button type="button" data-act="showcal" class="mcal">'+ico("cal")+'Month</button>'+
   '<span class="mdfeed '+f.c+'" id="mdFeed" title="'+esc(f.ti)+'"><i></i><span>'+esc(f.t)+'</span></span>'+
   '<span class="mdclock" id="mdClock" title="New York time">'+mdIc("clock",14)+'<span>'+mdNyTime()+' New York</span></span></div>'}
function mdTopTick(){const el=$("mdFeed"),ck=$("mdClock");if(!el||!ck)return;const f=mdFeed();if(el.className!=="mdfeed "+f.c)el.className="mdfeed "+f.c;const sp=el.querySelector("span");if(sp.textContent!==f.t)sp.textContent=f.t;if(el.title!==f.ti)el.title=f.ti;const t=mdNyTime()+" New York",cs=ck.querySelector("span");if(cs.textContent!==t)cs.textContent=t}
setInterval(mdTopTick,1000);
'''
R('const nb=(v,ic,t)=>',TOP+'const nb=(v,ic,t)=>')
R('  side.innerHTML=sideHtml();','  $("mdtop").innerHTML=mdTopHtml();side.innerHTML=sideHtml();')

# ---- 6. styles (appended at the end of the main style block, so they win over earlier rules)
CSS='''
/* ---------- MARKET DESK M3+M4: app shell ---------- */
:root{--mdtop:54px;--mddrag:0px;--mdh:calc(100vh - var(--mdtop) - var(--mddrag))}
:root.desk{--mddrag:28px}
.mdtop{height:var(--mdtop);display:flex;align-items:center;gap:18px;padding:0 20px;background:var(--bar);border-bottom:1px solid var(--line);position:relative;z-index:2}
:root.desk body{padding-top:var(--mddrag)}
.mdbrand{display:flex;align-items:center;gap:10px;width:192px;flex:none}
.mdlogo{flex:none}
.mdname{display:flex;flex-direction:column;line-height:1.15;min-width:0}
.mdname b{font-size:18px;font-weight:700;letter-spacing:-.01em;color:var(--ink);white-space:nowrap}
.mdname span{font-size:10.5px;color:var(--mut);white-space:nowrap}
.mdnav{flex:1;display:flex;justify-content:center;gap:2px;height:100%;min-width:0;overflow-x:auto;scrollbar-width:none}
.mdnav::-webkit-scrollbar{display:none}
.mdnav button{position:relative;display:flex;align-items:center;gap:7px;padding:0 11px;margin:8px 0;border:0;border-radius:8px;background:none;color:var(--ink2);font-size:13px;font-weight:500;white-space:nowrap;flex:none}
.mdnav button:hover{background:var(--soft);color:var(--ink)}
.mdnav button.on{background:var(--accs);color:var(--ink);font-weight:600}
.mdnav button.on svg{color:var(--acc)}
.mdnav button.on::after{content:"";position:absolute;left:10px;right:10px;bottom:-8px;height:2px;border-radius:2px;background:var(--acc)}
.mdright{display:flex;align-items:center;gap:12px;flex:none}
.mdfeed{display:inline-flex;align-items:center;gap:7px;height:28px;padding:0 11px;border-radius:999px;font-size:12px;font-weight:600;border:1px solid var(--line2);color:var(--mut);background:var(--soft);white-space:nowrap}
.mdfeed i{width:7px;height:7px;border-radius:50%;background:currentColor}
.mdfeed.on{color:var(--up);background:rgba(18,201,155,.10);border-color:rgba(18,201,155,.25)}
.mdfeed.on i{box-shadow:0 0 0 3px rgba(18,201,155,.18)}
.mdfeed.off{color:var(--warn);background:rgba(240,169,59,.10);border-color:rgba(240,169,59,.28)}
.mdfeed.rp{color:var(--acc);background:var(--accs);border-color:transparent}
.mdclock{display:flex;align-items:center;gap:6px;color:var(--ink2);font-size:12.5px;white-space:nowrap}
.mdclock svg{color:var(--mut)}
.mdright .aitoggle{align-items:center;gap:6px;border:1px solid var(--line2);background:var(--soft);color:var(--ink2);border-radius:8px;height:30px;padding:0 10px;font-size:12.5px}
.mdright .mcal{display:none;align-items:center;gap:6px;border:1px solid var(--line2);background:var(--soft);color:var(--ink2);border-radius:8px;height:30px;padding:0 10px;font-size:12.5px}
/* left column (was the sidebar); phone layout keeps this padding */
.side{padding:12px 12px 16px;gap:12px}
.side .cal .g{gap:2px}
.side .box{padding:10px}.side .mstat div div{padding:0;background:none}.side .mstat .k{white-space:nowrap}
/* calendar header as the Week board (gen2.py): space-between, 24x24 glyph buttons, 13 px title; ellipsis is a safety net only */
.side .cal .ch{justify-content:space-between;gap:0;margin:0;padding:12px 4px 6px}
.side .cal .ch b{flex:0 1 auto;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:13px;font-weight:600}
.side .cal .ch button{flex:none;width:24px;height:24px;padding:0;border-radius:6px;font-size:13px}
.desk .side{padding-top:12px}.desk .ai{padding-top:0}.desk .main{padding-top:16px}.desk .dk{padding-top:0}.desk .study{padding-top:0}
/* T-7: left column = 212 px card with 6 px gutters (Week board, spec 4); paddings from gen2.py page_other() */
@media(min-width:861px){
.shell .side{margin:6px;height:calc(var(--mdh) - 12px);padding:0;gap:0;background:var(--card);border:1px solid var(--line);border-radius:10px}
.side .cal.box{padding:0;margin:0;border:0;border-radius:0;background:none;box-shadow:none}
.side .cal .g{grid-template-columns:repeat(7,26px);justify-content:space-between;gap:4px 0;padding:0 10px}
.side .d{height:26px;border-radius:6px;font-size:11.5px;font-weight:500}
.side .mstat{gap:6px;margin:0;padding:12px 10px 0}
.side .mstat>div{border:1px solid var(--line);border-radius:8px;background:var(--soft);padding:8px 10px}
.side .mstat .k{font-size:11px}.side .mstat .v{font-size:15px;font-weight:600;margin-top:2px}
.side .sfoot{margin-top:auto;padding:8px 12px 10px;font-size:11px;line-height:1.5;gap:0;border-top:1px solid var(--line)}
.side .sidecal{border:0;border-bottom:1px solid var(--line);border-radius:0;background:none}
}
@media(max-width:1320px){.mdname span{display:none}.mdbrand{width:auto}.mdnav .mdtl{display:none}.mdnav button{padding:0 10px}}
@media(max-width:860px){.mdtop{position:sticky;top:0;gap:10px;padding:0 10px}.mdname{display:none}.mdclock span{display:none}.mdright .mcal{display:inline-flex}}
'''
R('\n</style>\n</head>',CSS+'</style>\n</head>')
open(P,'w').write(s)
print('M3+M4 applied',hashlib.sha256(s.encode()).hexdigest())

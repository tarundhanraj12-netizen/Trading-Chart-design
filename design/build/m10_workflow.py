"""M10 (F4): the rest of the Chart-tab left column, as on board-Desk-1440 / board-U11-left (design/mockup/gen2.py):
WORKFLOW, QUICK LINKS, the calendar fold and the footer; the collapsed 56 px strip gains FLOW and LINKS (spec 7).
Applies to app/market-desk.html only. Base: the PR #2/#3 merge 2cb2004 (9539ccd4...). Asserts the base SHA, refuses to run twice,
every replacement is exact-count and fails loudly.

What changes (Chart tab, view "exec", left column only; every other tab's left column renders byte-identical):
  - sideHtml(): the calendar box is built once (unchanged markup); on the Chart tab mdLeftHtml() lays the column out as the board:
      collapse chevron (M6, unchanged) | scroll area: MARKETS (M9, unchanged), WORKFLOW, QUICK LINKS, the "Calendar . month stats" fold
      (the same <details class="sidecal">, folded by default and remembered in sfpSideCal exactly as today; the green / red note moves
      inside it, U6) | footer, always visible: "Charts: <folder>" and "Back up now . last <date>" (the same data-act="backup" button,
      so backup() and its files are untouched).
  - WORKFLOW . <asset> (read only, nothing stored): 5 rows for the Chart tab's asset EX.sym, this week (weekOf(nyToday())):
      1 Weekly bias    = the existing CHK tick plans(week)[a].chk.bias     (sub-line: Tarun's own plan bias, never from price)
      2 Weekly profile = CHK tick chk.profile                              (sub-line: the Week tab's weekly profile wprof)
      3 News trigger   = CHK tick chk.news                                 (sub-line: next Be active release from beActive(); with folder access only)
      4 Execution      = done when this week has a trade for the asset in S.trades + deskTrades() (the Week tab's trade list, C.tw)
      5 Review         = done when every one of those trades has a process grade (A/B/C; the desk grade for desk trades)
    State circles: done = green check, current = the first step not done (blue ring), open = grey ring. A row opens the Journal on this
    week with the asset selected: its plan card holds the three ticks, the executions with their grades and the week's review.
  - QUICK LINKS: New journal entry (Journal, this week, the chart's asset, "+ Add trade" form open: the same state the newtrade action
    builds), Weekly plan, News calendar, Study library (data-view-go="plan" / "cal" / "study": the top bar's own navigation attribute).
  - strip (M6/M9): FLOW = 5 numbered state circles (same states, same click as the rows) and LINKS = the 4 links as icons, native tooltips.
  - a 1.5 s timer rebuilds the workflow rows in place only when their states / sub-lines change (positions or the calendar arriving
    while the Chart tab is open); no render(), no file reads, no writes.
  - review fix from the merge (m9m2_week_timeline.py 11b/11c): wtCentreW() and wtHeights() read the shell sizes at run time
    (left grid column, --mdtop, --mddrag) instead of the literals 224 / 54 / 28. Same numbers at the current CSS.
Not changed: chart engine, overlays, drawings, CHK / plans / trades data and their editors, backup(), session rules, ICT, Zones, Replay,
price scale, live feed, positions, the other 8 tabs, stored data. No new storage keys, no new checkboxes.
"""
import sys,hashlib
P='app/market-desk.html'
BASE='9539ccd4f1db7146c21fa27e98b0f38892d9d31af5018a312bada3a62b1c2c98'
raw=open(P,'rb').read(); s=raw.decode('utf-8')
if 'MARKET DESK M10' in s: sys.exit('M10 already applied')
if hashlib.sha256(raw).hexdigest()!=BASE: sys.exit('base SHA mismatch: expected '+BASE+', found '+hashlib.sha256(raw).hexdigest())
MD=chr(92)+'u00b7'  # the JS escape for the middle dot, as the app source writes it
def R(a,b,n=1):
    global s
    a=a.replace('@MD@',MD); b=b.replace('@MD@',MD)
    c=s.count(a)
    if c!=n: sys.exit(f'expected {n} x {a[:90]!r}, found {c}')
    s=s.replace(a,b)

# ---- 1. JS: workflow data + markup, quick links, strip groups, live refresh, shell-size helpers (before the left strip builder)
JS=r'''/* MARKET DESK M10: WORKFLOW (read only: the CHK ticks and this week's trades), QUICK LINKS, calendar fold and footer (left card + strip) */
const MD_LI={pen:'<rect x="3" y="2" width="9.5" height="12" rx="1.3"/><path d="M5.5 5h4.5M5.5 7.8h2.5M9 12.5l.4-1.7 3.4-3.4 1.3 1.3-3.4 3.4z"/>',
  plan:'<rect x="3" y="2.8" width="10" height="11" rx="1.3"/><path d="M6 2v1.8h4V2M5.6 7.3l1.2 1.2 2.4-2.4M5.6 11h4.8"/>',
  check:'<path d="M3.5 8.3l3 3 6-6.5"/>',right:'<path d="M6.2 4l4 4-4 4"/>'};
const mdLi=(k,z,sw)=>{const p=MD_LI[k]||MD_IC[k]||EXI_P[k];return exI(p.charAt(0)==="<"?p:'<path d="'+p+'"/>',z||16).replace('stroke-width="1.5"','stroke-width="'+(sw||1.5)+'"')};
/* step 3's sub-line: the next Be active release for the asset (existing beActive(); read only when the folder is reachable, as the Chart tab) */
function mdNewsSub(a,wk){if(!(desk&&desk.fs)||!EC.news)return"Medium or high release";const W=beActive(a,wk);if(W==null)return"Medium or high release";
  if(W.out)return"Out this week @MD@ no "+W.out+" news";if(!W.length)return"No release this week";
  const now=ecNowNY(),nowM=now?(dt(now.slice(0,10)).getTime()-dt(add(wk,-1)).getTime())/6e4+(+now.slice(11,13))*60+(+now.slice(14,16)):-1;
  const hm=m=>{const x=((m%1440)+1440)%1440;return String(Math.floor(x/60)).padStart(2,"0")+":"+String(x%60).padStart(2,"0")};
  const live=W.find(w=>nowM>=w.s&&nowM<=w.e);if(live)return"Window open to "+hm(live.e)+" @MD@ "+live.ev[0].txt;
  const nx=W.find(w=>w.s>nowM);if(!nx)return"No window left this week";const e=nx.ev[0];return DN3(add(add(wk,-1),Math.floor(e.t/1440)))+" "+hm(e.t)+" "+e.txt}
/* the five steps for asset a, this week; states from the stored ticks and trades only (nothing inferred, nothing written) */
function mdFlow(a){const wk=weekOf(nyToday()),p=plans(wk)[a]||{},c=p.chk||{},
  T=S.trades.concat(deskTrades()).filter(t=>t.week===wk&&t.asset===a).sort((x,y)=>((x.date||"")+(x.time||"")<(y.date||"")+(y.time||"")?-1:1)),g=T.filter(t=>t.process);
  const L=[["Weekly bias",!!c.bias,{long:"Long",short:"Short",wait:"Wait"}[p.bias]||"Bias not set"],
    ["Weekly profile",!!c.profile,{low:"Low formed",high:"High formed"}[p.wprof]||"High / low not formed yet"],
    ["News trigger",!!c.news,mdNewsSub(a,wk)],
    ["Execution",T.length>0,T.length?T.length+(T.length===1?" trade":" trades")+" this week":"No trade yet this week"],
    ["Review",T.length>0&&g.length===T.length,!T.length?"After the trade":g.length===T.length?"Graded "+g.map(t=>t.process).join(", "):g.length+" of "+T.length+" graded"]];
  const cur=L.findIndex(x=>!x[1]);return L.map((x,i)=>({n:i+1,t:x[0],st:x[1]?"done":i===cur?"cur":"open",sub:x[2]}))}
const MD_ST={done:"done",cur:"next step",open:"open"};
const mdFlowTip=(a,x)=>x.n+" @MD@ "+x.t+": "+MD_ST[x.st]+" @MD@ "+x.sub+" @MD@ opens "+a+" in the Journal (this week)";
const mdFlowSig=(a,L)=>a+"|"+L.map(x=>x.st+":"+x.sub).join("|");let MDFS="";
function mdFlowRows(a,L){return L.map(x=>'<button type="button" class="mdwr '+x.st+'" data-mdgo="week" data-mda="'+esc(a)+'" data-mdstep="'+x.n+'" title="'+esc(mdFlowTip(a,x))+'" aria-label="'+esc(mdFlowTip(a,x))+'"'+(x.st==="cur"?' aria-current="step"':"")+'>'+
  '<span class="mdwt"><b>'+esc(x.t)+'</b><small>'+esc(x.sub)+'</small></span><span class="mdwm" aria-hidden="true">'+(x.st==="done"?mdLi("check",12,2.4):"")+'</span></button>').join("")}
function mdFlowStripRows(a,L){return L.map(x=>'<button type="button" class="lsf '+x.st+'" data-mdgo="week" data-mda="'+esc(a)+'" data-mdstep="'+x.n+'" title="'+esc(mdFlowTip(a,x))+'" aria-label="'+esc(mdFlowTip(a,x))+'"'+(x.st==="cur"?' aria-current="step"':"")+'>'+
  '<i aria-hidden="true">'+(x.st==="done"?mdLi("check",12,2.4):x.n)+'</i></button>').join("")}
function mdFlowCard(){const a=EX.sym||"",L=mdFlow(a);MDFS=mdFlowSig(a,L);
  return'<section class="mdwf" aria-label="Workflow"><div class="mdwh"><span>WORKFLOW @MD@ '+esc(a)+'</span></div><div class="mdwl" data-mdflow="card">'+mdFlowRows(a,L)+'</div></section>'}
/* quick links: real destinations only. Three use the top bar's data-view-go; "New journal entry" opens the Journal like the rows plus the newtrade form */
const MD_QL=[["pen","New journal entry","opens the Journal on this week with a new trade for "],["plan","Weekly plan","opens the Week tab","plan"],["calendar","News calendar","opens the Calendar tab","cal"],["studies","Study library","opens the Studies tab","study"]];
const mdQlAttr=(q,a)=>(q[3]?'data-view-go="'+q[3]+'"':'data-mdgo="week" data-mda="'+esc(a)+'" data-mdnew="1"')+' title="'+esc(q[1]+": "+q[2]+(q[3]?"":a))+'" aria-label="'+esc(q[1]+": "+q[2]+(q[3]?"":a))+'"';
function mdLinksCard(){const a=EX.sym||"";
  return'<section class="mdql" aria-label="Quick links"><div class="mdwh"><span>QUICK LINKS</span></div><div class="mdqx">'+MD_QL.map(q=>'<button type="button" class="mdqr" '+mdQlAttr(q,a)+'>'+mdLi(q[0])+'<span>'+esc(q[1])+'</span></button>').join("")+'</div></section>'}
/* strip groups: FLOW (numbered state circles) and LINKS (icons) between MARKETS and the calendar / backup buttons */
function mdFlowStrip(){const a=EX.sym||"",L=mdFlow(a);MDFS=mdFlowSig(a,L);
  return'<span class="lsdv" aria-hidden="true"></span><span class="lslab">FLOW</span><div class="lsfl" role="group" aria-label="Workflow" data-mdflow="strip">'+mdFlowStripRows(a,L)+'</div>'+
    '<span class="lsdv" aria-hidden="true"></span><span class="lslab">LINKS</span><div class="lsql" role="group" aria-label="Quick links">'+MD_QL.map(q=>'<button type="button" class="lsq" '+mdQlAttr(q,a)+'>'+mdLi(q[0])+'</button>').join("")+'</div>'}
/* the expanded Chart-tab column: MARKETS, WORKFLOW, QUICK LINKS and the calendar fold scroll; the footer stays visible */
function mdLeftHtml(calb){const lb=S.settings&&S.settings.lastBackup;
  return'<button type="button" class="lcb" data-act="exl" aria-expanded="true" aria-label="Collapse the left panel" title="Collapse the left panel">'+exIp("lc")+'</button>'+
    '<div class="mdlc">'+mdWlCard()+mdFlowCard()+'<div class="mkd"></div>'+mdLinksCard()+
    '<details class="sidecal mdfold"'+(S.sideCal?" open":"")+'><summary class="mdsum"><span>'+exIp("cal")+'Calendar @MD@ month stats</span>'+mdLi("right",13)+'</summary>'+calb+'<p class="mdnote">Green and red days show that day\'s result.</p></details></div>'+
    '<div class="sfoot mdft"><span>Charts: '+esc(folder())+'</span><span><button type="button" class="link" data-act="backup" style="padding:0">Back up now</button>'+(lb?' @MD@ last '+esc(lb):"")+'</span></div>'}
/* positions or the calendar can arrive while the Chart tab is open: rebuild only the workflow rows, and only when a state or sub-line changed */
function mdFlowLive(){if(S.view!=="exec")return;const box=document.querySelectorAll("#side [data-mdflow]");if(!box.length)return;const a=EX.sym||"",L=mdFlow(a),sig=mdFlowSig(a,L);if(sig===MDFS)return;MDFS=sig;
  box.forEach(el=>{el.innerHTML=el.getAttribute("data-mdflow")==="strip"?mdFlowStripRows(a,L):mdFlowRows(a,L)})}
setInterval(mdFlowLive,1500);
/* MARKET DESK M10 (review fix from the merge): shell sizes read at run time instead of the literals 54 / 28 / 224 */
function mdCssPx(n,f){try{const v=parseFloat(getComputedStyle(document.documentElement).getPropertyValue(n));return isFinite(v)?v:f}catch(e){return f}}
function mdSideW(){try{const v=parseFloat(getComputedStyle(shell).gridTemplateColumns);return isFinite(v)&&v>0?v:224}catch(e){return 224}}
'''
R('function exLStrip(){',JS+'function exLStrip(){')

# ---- 2. collapsed strip: FLOW and LINKS after MARKETS (calendar and Back up now stay pinned below)
R('''title="Expand the left panel">'+exIp("lx")+'</button>'+mdWlStrip()+'<span class="lfill"></span>''',
  '''title="Expand the left panel">'+exIp("lx")+'</button>'+mdWlStrip()+mdFlowStrip()+'<span class="lfill"></span>''')

# ---- 3. expanded left card: build the (unchanged) calendar box once; the Chart tab lays it out with mdLeftHtml, other tabs as before
R(r'''  return (S.view==="exec"?'<button type="button" class="lcb" data-act="exl" aria-expanded="true" aria-label="Collapse the left panel" title="Collapse the left panel">'+exIp("lc")+'</button>':"")+(S.view==="exec"?mdWlCard():"")+(S.view==="exec"?'<details class="sidecal"'+(S.sideCal?" open":"")+'><summary>Calendar @MD@ month stats</summary>':"")+'<div class="cal box">''',
  r'''  const calb='<div class="cal box">''')
R(r'''fmt(ms.avg)+'</div></div></div></div></div>'+(S.view==="exec"?'</details>':"")+
   '<div class="sfoot">''',
  r'''fmt(ms.avg)+'</div></div></div></div></div>';
  if(S.view==="exec")return mdLeftHtml(calb);
  return calb+
   '<div class="sfoot">''')

# ---- 4. click: workflow rows / strip circles and "New journal entry" open the Journal on this week with the chart's asset selected
#         (the same state changes as "This week" + picking the asset; mdnew adds the newtrade form), then the top bar's navigation line
R('''  if(d.viewGo){S.view=d.viewGo;''',
  '''  if(d.mdgo==="week"&&d.mda){S.ws=weekOf(nyToday());S.day="";S.month="";S.editEv=false;S.pfa="";S.delAsk="";S.assetEdit=null;S.sel=d.mda;S.form=null;S.target="plan";
    if(d.mdnew){const today=nyToday(),dd=S.day||(weekOf(today)===S.ws?today:S.ws);S.form={asset:S.sel,date:dd,time:"",side:(plans()[S.sel]||{}).bias==="short"?"short":"long",usd:null,r:null,process:"",note:"",tags:[],charts:[]};S.target="trade"}
    S.view="week";try{localStorage.setItem("sfpView",S.view)}catch(x){}main.scrollTop=0;render();return}
  if(d.viewGo){S.view=d.viewGo;''')

# ---- 5. review fix: Week timeline geometry from the shell at run time (same numbers at the current CSS)
R('return vw-224-pad-lc-rc-2*(big?8:6)}','return vw-mdSideW()-pad-lc-rc-2*(big?8:6)}')
R('vh=(window.innerHeight||900)-54-(document.documentElement.classList.contains("desk")?28:0),','vh=(window.innerHeight||900)-mdCssPx("--mdtop",54)-mdCssPx("--mddrag",0),')

# ---- 6. CSS (gen2.py at 1440: section header 14/12/8, 11/600 +.06em text.3; workflow rows min 34, title 12.5, sub 11, 18 px circles;
#         links 27 px rows, 16 px icons, gap 10; fold row 28 px under a border with 6 px padding; footer 4/12/10, 11 px, line 1.45;
#         strip: divider 36 px, FLOW circles 20 px in 44 x 26 buttons, LINKS 16 px icons in 44 x 26). Tokens only; the open ring is
#         var(--mut) mixed 70% into the card (about #656E7B; board #646E7F).
CSS=r'''
/* ---------- MARKET DESK M10: workflow, quick links, calendar fold, footer (board-Desk-1440, board-U11-left) ---------- */
.side .mdlc{flex:1 1 auto;min-height:0;display:flex;flex-direction:column;overflow-x:hidden;overflow-y:auto}
.side .mdlc>.mkc,.side .mdwf,.side .mdql{flex:none}
.side .mdwh{display:flex;align-items:center;padding:14px 12px 8px}
.side .mdwh span{font-size:11px;font-weight:600;letter-spacing:.06em;color:var(--mut);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.side .mdwl{display:flex;flex-direction:column;padding:0 6px}
.side .mdwr{display:flex;align-items:center;justify-content:space-between;gap:8px;min-height:34px;padding:0 8px;margin:0;border:0;border-radius:7px;background:transparent;color:var(--ink);text-align:left;cursor:pointer;font:inherit}
.side .mdwr:hover{background:color-mix(in srgb,var(--ink) 4%,transparent)}
.side .mdwr.cur{background:var(--soft)}
.side .mdwr.cur:hover{background:color-mix(in srgb,var(--ink) 4%,var(--soft))}
.side .mdwt{display:flex;flex-direction:column;min-width:0;line-height:1.25}
.side .mdwt b{font-size:12.5px;font-weight:600;color:var(--ink)}
.side .mdwr.open .mdwt b{font-weight:500;color:var(--ink2)}
.side .mdwt small{font-size:11px;color:var(--mut);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.side .mdwm{flex:none;width:18px;height:18px;box-sizing:border-box;border-radius:50%;display:grid;place-items:center}
.side .mdwr.done .mdwm{background:var(--chk);color:var(--page)}
.side .mdwr.cur .mdwm{border:2px solid var(--acc)}
.side .mdwr.cur .mdwm::after{content:"";width:6px;height:6px;border-radius:50%;background:var(--acc)}
.side .mdwr.open .mdwm{border:1.5px solid color-mix(in srgb,var(--mut) 70%,var(--card))}
.side .mdqx{display:flex;flex-direction:column;padding:0 6px 8px}
.side .mdqr{display:flex;align-items:center;gap:10px;height:27px;padding:0 8px;margin:0;border:0;border-radius:7px;background:transparent;color:var(--ink2);font:inherit;font-size:12.5px;text-align:left;cursor:pointer}
.side .mdqr svg{flex:none;color:var(--mut)}
.side .mdqr:hover{background:color-mix(in srgb,var(--ink) 4%,transparent);color:var(--ink)}
.side .mdfold{flex:none;margin-top:auto;border:0;border-top:1px solid var(--line);border-radius:0;background:none;padding:6px 6px 0}
.side .mdfold>.mdsum{display:flex;align-items:center;justify-content:space-between;height:28px;padding:0 8px;border:0;border-radius:7px;list-style:none;font-size:12.5px;font-weight:400;color:var(--ink2);cursor:pointer}
.side .mdfold>.mdsum::-webkit-details-marker{display:none}
.side .mdfold>.mdsum>span{display:flex;align-items:center;gap:10px}
.side .mdfold>.mdsum svg{flex:none;color:var(--mut)}
.side .mdfold>.mdsum:hover{background:color-mix(in srgb,var(--ink) 4%,transparent);color:var(--ink)}
.side .mdfold[open]>.mdsum{border-bottom:0;margin-bottom:8px}
.side .mdfold[open]>.mdsum>svg{transform:rotate(90deg)}
.side .mdnote{margin:10px 6px 2px;font-size:11px;line-height:1.45;color:var(--mut)}
.side .sfoot.mdft{flex:none;margin-top:0;padding:4px 12px 10px;line-height:1.45;border-top:0}
.side .mdwr:focus-visible,.side .mdqr:focus-visible,.side .mdsum:focus-visible,.lstrip .lsf:focus-visible,.lstrip .lsq:focus-visible{outline:2px solid var(--acc);outline-offset:-2px}
.lstrip .lsdv{flex:none;width:36px;height:1px;margin-top:6px;background:var(--line)}
.lstrip .lsfl,.lstrip .lsql{flex:none;display:flex;flex-direction:column;align-items:center;gap:2px}
.lstrip .lsf,.lstrip .lsq{flex:none;width:44px;height:26px;box-sizing:border-box;padding:0;margin:0;border:0;border-radius:7px;background:transparent;display:grid;place-items:center;cursor:pointer;font:inherit;color:var(--mut)}
.lstrip .lsf:hover,.lstrip .lsq:hover{background:color-mix(in srgb,var(--ink) 4%,transparent);color:var(--ink)}
.lstrip .lsf.cur{background:var(--soft)}
.lstrip .lsf i{width:20px;height:20px;box-sizing:border-box;border-radius:50%;display:grid;place-items:center;font-style:normal;font-size:10px;font-weight:600;line-height:1}
.lstrip .lsf.done i{background:var(--chk);color:var(--page)}
.lstrip .lsf.cur i{border:2px solid var(--acc);color:var(--acc);font-weight:700}
.lstrip .lsf.open i{border:1.5px solid color-mix(in srgb,var(--mut) 70%,var(--card));color:var(--mut)}
@media(max-width:860px){.lstrip .lsfl,.lstrip .lsql{flex-direction:row}.lstrip .lsdv{display:none}}
'''
R('</style>\n','/* MARKET DESK M10 */'+CSS+'</style>\n')
out=s.encode('utf-8')
open(P,'wb').write(out)
print('M10 applied; sha256',hashlib.sha256(out).hexdigest())

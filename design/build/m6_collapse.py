"""M6 (F3): independent collapse of the left column, right column and bottom panel on the Chart tab.
Applies to app/market-desk.html only (refuses to run twice). Base: M5 (682026ee).
What changes (Chart tab, view "exec", only):
  - left column -> 56 px strip (grid column 68 = 56 + 2 x 6 gutters); key sfpExL ("1" = collapsed)
  - right column -> 40 px strip; the existing Panels toggle (button, "]", key sfpExSide) is now this collapse (T-14);
    a stored "" (closed) means right-collapsed, anything else (incl. none) = open
  - bottom panel -> 36 px bar; key sfpExB ("1" = collapsed)
  - all three independent, first launch all open (decision H). Each change goes through the existing render() path:
    exMount re-attaches the same chart box, the existing ResizeObserver/autoSize resizes the chart (no new resize code).
  - collapse chevrons: left card top-right (<<), right panel top-right (>), bottom-panel right end (v / ^), as gen2.py boards.
Interim strip contents (T-14; only features that exist today, every control has a native title tooltip):
  left strip: expand, Calendar (reopens the column with the calendar fold open), Back up now (the existing backup action);
  right strip: expand. No MARKETS / FLOW / LINKS (M9, M10) and no Context / Drawings / Layers / Today's Focus icons (M11-M13).
Not changed: chart engine, overlays, drawings, logic, other tabs, stored data. Narrow-window behaviour (spec 7: <1280 overlay,
<1100 left strip) is NOT implemented here (needs state logic, not CSS only) -> reported, deferred to M16."""
import sys,hashlib
P='app/market-desk.html'; s=open(P).read()
if 'MARKET DESK M6' in s: sys.exit('M6 already applied')
if 'MARKET DESK M5' not in s: sys.exit('M5 must be applied first')
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: sys.exit(f'expected {n} x {a[:80]!r}, found {c}')
    s=s.replace(a,b)

# ---- 1. state + icons
R('try{S.exSide=localStorage.getItem("sfpExSide")!==""}catch(e){}',
  '''try{S.exSide=localStorage.getItem("sfpExSide")!==""}catch(e){}
/* MARKET DESK M6: independent collapse (left / right / bottom); each remembered under its own key, all open on first launch */
try{S.exL=localStorage.getItem("sfpExL")==="1";S.exB=localStorage.getItem("sfpExB")==="1"}catch(e){}
const exI=(p,z)=>'<svg width="'+(z||14)+'" height="'+(z||14)+'" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+p+'</svg>';
const EXI_P={lx:'M3.5 4l4 4-4 4M8.5 4l4 4-4 4',lc:'M12.5 4l-4 4 4 4M7.5 4l-4 4 4 4',rc:'M6.2 4l4 4-4 4',rx:'M9.8 4l-4 4 4 4',bc:'M4 6.2l4 4 4-4',bx:'M4 9.8l4-4 4 4',
  cal:'<rect x="2.5" y="3.5" width="11" height="10" rx="1.5"/><path d="M2.5 6.5h11M5.5 2v3M10.5 2v3"/><path d="M5.5 11.5v-2M8 11.5v-3M10.5 11.5v-1.5"/>',
  save:'<path d="M3 2.5h8l2.5 2.5v8.5h-10.5z"/><path d="M5.5 2.5v3h5v-3M5.5 13.5V9.5h5v4"/>'};
const exIp=k=>exI(EXI_P[k].charAt(0)==="<"?EXI_P[k]:'<path d="'+EXI_P[k]+'"/>',k==="cal"||k==="save"?16:14);
const exSave=(k,v)=>{try{localStorage.setItem(k,v?"1":"")}catch(e){}};
function exLStrip(){const lb=S.settings&&S.settings.lastBackup;
  return'<div class="lstrip" role="group" aria-label="Left panel (collapsed)"><button type="button" class="lsb lx" data-act="exl" aria-expanded="false" aria-label="Expand the left panel" title="Expand the left panel">'+exIp("lx")+'</button><span class="lfill"></span>'+
    '<button type="button" class="lsb" data-act="excal" aria-label="Calendar and month stats" title="Calendar \\u00b7 month stats (opens the left panel)">'+exIp("cal")+'</button>'+
    '<button type="button" class="lsb lbk" data-act="backup" aria-label="Back up now" title="Back up now'+(lb?' \\u00b7 last '+esc(lb):"")+' \\u00b7 Charts: '+esc(folder())+'">'+exIp("save")+'</button></div>'}''')

# ---- 2. markup: grid classes, right collapse button + strip, bottom panel button
R('(S.exSide?" exsb":"")+\'" aria-label="Chart">\'','(S.exSide?" exsb":" exsc")+(S.exB?" exbc":"")+\'" aria-label="Chart">\'')
R('''sd='<aside class="exside" aria-label="Panels"><details data-exsec="ses"\'''','''sd='<aside class="exside" aria-label="Panels"><button type="button" class="exsx" data-act="exside" aria-expanded="true" aria-label="Collapse the right panel" title="Collapse the right panel (])">'+exIp("rc")+'</button><details data-exsec="ses"\'''')
R('''  h+='<div class="exmain"><div id="exSlot" class="exslot"></div>'+sd+'<section class="exbp" aria-label="Bottom panel"></section></div>';''',
  '''  else sd='<aside class="exside exstrip" aria-label="Panels (collapsed)"><button type="button" class="exsx" data-act="exside" aria-expanded="false" aria-label="Expand the right panel" title="Expand the right panel (])">'+exIp("rx")+'</button></aside>';
  h+='<div class="exmain"><div id="exSlot" class="exslot"></div>'+sd+'<section class="exbp" aria-label="Bottom panel"><button type="button" class="exbx" data-act="exb" aria-expanded="'+!S.exB+'" aria-label="'+(S.exB?"Expand":"Collapse")+' the bottom panel" title="'+(S.exB?"Expand":"Collapse")+' the bottom panel">'+exIp(S.exB?"bx":"bc")+'</button></section></div>';''')

# ---- 3. left column: strip when collapsed (Chart tab only); collapse button when open
R('function sideHtml(){\n','function sideHtml(){\n  if(S.view==="exec"&&S.exL)return exLStrip();\n')
R('''return (S.view==="exec"?'<details class="sidecal"\'''','''return (S.view==="exec"?'<button type="button" class="lcb" data-act="exl" aria-expanded="true" aria-label="Collapse the left panel" title="Collapse the left panel">'+exIp("lc")+'</button>':"")+(S.view==="exec"?'<details class="sidecal"\'''')
R('shell.classList.toggle("navc",false);','shell.classList.toggle("navc",false);shell.classList.toggle("exl",S.view==="exec"&&!!S.exL);')

# ---- 4. click handlers (next to the existing exside handler, which stays as the right-panel collapse)
R('''  if(d.act==="exside"){S.exSide=!S.exSide;try{localStorage.setItem("sfpExSide",S.exSide?"1":"")}catch(x){}render();return}''',
  '''  if(d.act==="exside"){S.exSide=!S.exSide;try{localStorage.setItem("sfpExSide",S.exSide?"1":"")}catch(x){}render();return}
  if(d.act==="exl"){S.exL=!S.exL;exSave("sfpExL",S.exL);render();return}
  if(d.act==="exb"){S.exB=!S.exB;exSave("sfpExB",S.exB);render();return}
  if(d.act==="excal"){S.exL=false;exSave("sfpExL",false);S.sideCal=true;try{localStorage.setItem("sfpSideCal","1")}catch(x){}render();return}''')

# ---- 5. CSS
CSS='''
/* ---------- MARKET DESK M6: independent collapse (left 56 / right 40 / bottom 36) ---------- */
.exsx,.lcb,.exbx,.lsb.lx{border:1px solid var(--line2);border-radius:7px;background:var(--soft);color:var(--ink2);display:grid;place-items:center;padding:0;cursor:pointer;font:inherit}
.exsx:hover,.lcb:hover,.exbx:hover,.lsb:hover{color:var(--ink);background:var(--accs)}
.exside .exsx{position:sticky;top:0;align-self:flex-end;flex:none;width:26px;height:26px;margin:0 -4px -32px 0;z-index:2}
.exside.exstrip .exsx{position:static;align-self:center;width:30px;height:30px;margin:0}
.exside.exstrip{align-items:center;padding:6px 0;overflow:hidden;gap:4px}
.exw2 .exbp{position:relative;overflow:hidden}
.exbx{position:absolute;right:10px;top:5px;width:28px;height:28px}
.exw2.exbc .exbx{top:3px}
.shell .side{position:relative}
.side .lcb{position:absolute;top:6px;right:8px;width:24px;height:24px;z-index:2}
.side .lstrip{flex:1 1 auto;min-height:0;display:flex;flex-direction:column;align-items:center;gap:2px;padding:6px 0}
.lstrip .lsb{width:44px;height:28px;flex:none;display:grid;place-items:center;padding:0;border:0;border-radius:7px;background:none;color:var(--ink2);cursor:pointer;font:inherit}
.lstrip .lsb.lx{border:1px solid var(--line2);background:var(--soft)}
.lstrip .lsb.lbk{color:var(--acc);margin-bottom:6px}
.lstrip .lfill{flex:1}
@media(min-width:861px){
.shell.exl.dkwide{grid-template-columns:68px minmax(0,1fr)}
.exw2.exsc{grid-template-columns:minmax(0,1fr) 40px}
.exw2.exbc{grid-template-rows:minmax(48px,auto) minmax(0,1fr) 36px}
.exw2 .exside.exstrip{grid-column:2;grid-row:2/4}
.exw2.focus.exsc,.exw2.focus.exbc{grid-template-columns:minmax(0,1fr);grid-template-rows:minmax(0,1fr)}
}
@media(max-width:860px){.exw2.exsc{grid-template-columns:minmax(0,1fr)}.exw2 .exside.exstrip{grid-column:1;grid-row:3;flex-direction:row;justify-content:center}.side .lstrip{flex-direction:row;justify-content:center;padding:4px}.lstrip .lfill{display:none}.side .lcb{display:none}}
'''
R('</style>\n','/* MARKET DESK M6 */'+CSS+'</style>\n')
open(P,'w').write(s)
print('M6 applied. sha256',hashlib.sha256(s.encode()).hexdigest())

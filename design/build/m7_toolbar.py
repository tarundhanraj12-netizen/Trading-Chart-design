"""M7 (F5): the Chart-tab toolbar row as separate cards, as on board-Desk-1440 (gen2.py toolbar).
Applies to app/market-desk.html only (refuses to run twice). Base: M6 (4d38161e).
What changes (Chart tab, view "exec", toolbar markup + CSS only; every control keeps its existing data-act / data-extf / data-exps / data-exlay hook):
  - asset <select> -> asset button (symbol, "cTrader CFD", chevron) opening a list; each row is the existing data-exsym switch.
    The list also carries what the starred "pick pills" showed (star, suggested-session dot, LONG/SHORT bias tag), so no function is lost.
  - timeframes: one segmented card, all 8 (existing data-extf)
  - price scale card: icon + Auto/Manual + chevron; same menu (exScHtml: Auto, every Fit item, Reset)
  - Replay card (existing data-act="exreplay"); Layers icon card (the existing full Layers panel, exLayHtml, unchanged)
  - ICT and Zones cards: the existing ICT rows / Zones rows of exLayHtml, shown on their own (exLayHtml(pt) filters; no new toggles)
  - Undo card: calls the existing dkUndo() (same as Cmd/Ctrl+Z; new data-act="exundo")
  - Focus card (existing data-act="exfocus"); refresh and the "..." menu kept as icon cards next to Undo
  - removed: the toolbar Offline/Live pill (the top-bar pill shows the same state, mdFeed(): Live / Offline / Replay);
    the "Panels" toolbar button (since M6 the right panel has its own collapse chevron / strip button; "]" key unchanged);
    the starred pick pills (merged into the asset list)
Not changed: chart engine, overlays, drawings, logic, other tabs, stored data, keyboard shortcuts."""
import sys,hashlib
P='app/market-desk.html'; s=open(P).read()
if 'MARKET DESK M7' in s: sys.exit('M7 already applied')
if 'MARKET DESK M6' not in s: sys.exit('M6 must be applied first')
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: sys.exit(f'expected {n} x {a[:80]!r}, found {c}')
    s=s.replace(a,b)
def RB(start,end,new):
    """replace the span from start (exactly 1x) up to (not including) end (exactly 1x after start)"""
    global s
    if s.count(start)!=1: sys.exit(f'start count {s.count(start)}: {start[:60]!r}')
    i=s.index(start); j=s.index(end,i)
    if s[i:].count(end)<1 or s.count(end)!=1: sys.exit(f'end count {s.count(end)}: {end[:60]!r}')
    s=s[:i]+new+s[j:]

# ---- 1. icons for the cards (same paths as the board's build.py IC set, 16 px grid)
R('const exSave=(k,v)=>{',
r'''/* MARKET DESK M7: toolbar card icons (paths as on the board) */
const EXT_P={chev:'<path d="M4 6.2l4 4 4-4"/>',scale:'<path d="M8 2.2v11.6M5.6 4.6L8 2.2l2.4 2.4M5.6 11.4L8 13.8l2.4-2.4M3 8h2M11 8h2"/>',replay:'<circle cx="8" cy="8" r="6"/><path d="M6.7 5.6l3.6 2.4-3.6 2.4z" fill="currentColor"/>',
  ict:'<circle cx="8" cy="8" r="5.5"/><circle cx="8" cy="8" r="2.5"/><path d="M8 1v2.2M8 12.8V15M1 8h2.2M12.8 8H15"/>',zones:'<rect x="2" y="3" width="12" height="4" rx="1"/><rect x="2" y="9" width="12" height="4" rx="1" stroke-dasharray="2 1.6"/>',
  layers:'<path d="M8 2.3l6 3.1-6 3.1-6-3.1z"/><path d="M2 8.4l6 3.1 6-3.1M2 11.2l6 3.1 6-3.1"/>',undo:'<path d="M5.2 3.8L2.6 6.4 5.2 9"/><path d="M2.6 6.4h7a3.6 3.6 0 0 1 0 7.2H7"/>',
  expand:'<path d="M9.5 2.5h4v4M13.5 2.5L9.3 6.7M6.5 13.5h-4v-4M2.5 13.5l4.2-4.2"/>',refresh:'<path d="M13.2 8a5.2 5.2 0 1 1-1.6-3.8"/><path d="M13.3 2.3v2.6h-2.6"/>'};
const exIt=(k,z,c)=>exI(EXT_P[k],z).replace('aria-hidden="true">','aria-hidden="true"'+(c?' style="color:'+c+'"':"")+'>');
const exSave=(k,v)=>{''')

# ---- 2. asset rows (the starred chips become rows of the asset list; also compute `cur` as before)
RB('''  const chips=starred?list.map(chip).join(""):"";if(!cur)chip(EX.sym);''','''  h+='<div class="extb" role="toolbar"''','''  const chips=starred||S.exAs?(S.exAs?[...list,...all.filter(a=>list.indexOf(a)<0)]:list).map(chip).join(""):"";if(!cur)chip(EX.sym);
''')
R('''    return'<button type="button" role="tab" aria-selected="'+(a===EX.sym)+'" class="'+(a===EX.sym?"on":"")+'" data-exsym="'+esc(a)+'"><i class="dot '+(g?(g.ny?"ny":"ld"):"")+'"></i>'+esc(a)+(b==="long"||b==="short"?' <em class="tag '+(b==="long"?"lg":"sh")+'">'+b.toUpperCase()+'</em>':"")+'</button>'};''',
r'''    return'<button type="button" role="option" aria-selected="'+(a===EX.sym)+'" class="exlr exasr'+(a===EX.sym?" on":"")+'" data-exsym="'+esc(a)+'"><i class="dot '+(g?(g.ny?"ny":"ld"):"")+'" title="'+(g?(g.ny?"Suggested session: New York":"Suggested session: London"):"")+'"></i><span class="exasn">'+(P[a]&&P[a].star?'<i class="exst" aria-label="Starred">★</i>':"")+esc(a)+'</span>'+(b==="long"||b==="short"?'<em class="exbt2 '+(b==="long"?"lg":"sh")+'">'+b.toUpperCase()+'</em>':"")+(a===EX.sym?'<i class="exck">✓</i>':"")+'</button>'};''')

# the row builder must not start loading price files for assets the old toolbar did not load (exData() loads on first ask):
# old = the starred chips + the current asset; the other list rows only read what is already cached (DK.data)
R('const chip=a=>{const D=exData(a),R=D?exRules','const chip=a=>{const D=(starred&&list.indexOf(a)>=0)||a===EX.sym?exData(a):(DK.data[a]||null),R=D?exRules')

# ---- 3. toolbar markup
RB('''  h+='<div class="extb" role="toolbar"''','''  EX.tfHide=EX_TF''',
r'''  h+='<div class="extb" role="toolbar" aria-label="Chart tools">'+
    '<div class="exlayw tbasw"><button type="button" class="tba'+(S.exAs?" on":"")+'" data-act="exas" aria-haspopup="listbox" aria-expanded="'+!!S.exAs+'" aria-label="Asset: '+esc(EX.sym)+'" title="Choose the asset"><span class="tbas"><b>'+esc(EX.sym)+'</b><small>cTrader CFD</small></span>'+exIt("chev",14,"var(--mut)")+'</button>'+
      (S.exAs?'<div class="exlayp exas" role="listbox" aria-label="Asset">'+chips+'</div>':"")+'</div>'+
    '<div class="tbtf" role="group" aria-label="Timeframe">'+Object.entries(EX_TF).map(([k,v])=>'<button type="button" class="'+(EX.tf===k?"on":"")+'" aria-pressed="'+(EX.tf===k)+'" data-extf="'+k+'">'+({m1:"1m",m5:"5m",m15:"15m"}[k]||v[0])+'</button>').join("")+'</div>'+
    '<div class="exlayw"><button type="button" class="tbb exscb'+(S.exSc?" on":"")+'" data-act="exsc" aria-expanded="'+!!S.exSc+'" aria-label="Price scale" title="Price scale (Alt+R resets)">'+exIt("scale",15,"var(--ink2)")+'<span class="tbl">'+exPsLabel()+'</span>'+exIt("chev",12,"var(--mut)")+'</button>'+(S.exSc?exScHtml():"")+'</div>'+
    '<button type="button" class="tbb'+(EX.rp||EX.rpPick?" on":"")+'" data-act="exreplay" title="Bar replay (Shift+←/→ steps)" aria-label="Replay">'+exIt("replay",15)+'<span class="tbl tbx">Replay</span></button>'+
    '<div class="exlayw"><button type="button" class="tbb'+(S.exLay==="ict"?" on":"")+'" data-act="exict" aria-haspopup="dialog" aria-expanded="'+(S.exLay==="ict")+'" aria-label="ICT" title="ICT levels">'+exIt("ict",15,"var(--acc)")+'<span class="tbl tbx">ICT</span>'+exIt("chev",12,"var(--mut)")+'</button>'+(S.exLay==="ict"?exLayHtml("ict"):"")+'</div>'+
    '<div class="exlayw"><button type="button" class="tbb'+(S.exLay==="zn"?" on":"")+'" data-act="exzn" aria-haspopup="dialog" aria-expanded="'+(S.exLay==="zn")+'" aria-label="Zones" title="Zones">'+exIt("zones",15,"var(--dn)")+'<span class="tbl tbx">Zones</span>'+exIt("chev",12,"var(--mut)")+'</button>'+(S.exLay==="zn"?exLayHtml("zn"):"")+'</div>'+
    '<div class="exlayw tblay"><button type="button" class="tbi'+(S.exLay===true?" on":"")+'" data-act="exlay" aria-haspopup="dialog" aria-expanded="'+(S.exLay===true)+'" aria-label="Layers" title="Layers">'+exIt("layers",16)+'</button>'+(S.exLay===true?exLayHtml():"")+'</div>'+
    '<span class="exnote">'+(cur&&cur.D&&EX.tf==="m1"&&!((DK.data[cur.a]||{}).m1||[]).length?"No 1-minute prices yet: they come from the cTrader live feed on your Mac":cur&&cur.D===null?"Loading prices…":cur&&cur.D===false?"No cTrader prices for "+esc(cur.a):(wd===0||wd===6)?"Weekend: rules read for the next trading day":"")+'</span>'+
    '<div class="exslots" data-slots="compare memory" aria-hidden="true"></div>'+
    '<button type="button" class="tbi tbr" data-act="exrefresh" title="Reload the latest cTrader prices and calendar" aria-label="Refresh chart">'+exIt("refresh",16)+'</button>'+
    '<div class="exlayw"><button type="button" class="tbi'+(S.exMore?" on":"")+'" data-act="exmore" aria-expanded="'+!!S.exMore+'" title="More" aria-label="More actions">⋯</button>'+(S.exMore?'<div class="exlayp exmorep" role="menu"><button type="button" class="exlr" role="menuitem" data-act="exfibclr"><span>Remove this asset’s fibs…<small>Asks first · ⌘Z undoes</small></span></button></div>':"")+'</div>'+
    '<button type="button" class="tbi" data-act="exundo" title="Undo (⌘Z)" aria-label="Undo">'+exIt("undo",16)+'</button>'+
    '<button type="button" class="tbfo" data-act="exfocus" title="Focus Mode (F)" aria-label="Focus Mode">'+exIt("expand",18)+'</button></div>';
''')

# ---- 4. exLayHtml(pt): "ict" / "zn" show their own rows, no argument = the whole Layers panel (unchanged)
R('function exLayHtml(){','function exLayHtml(pt){')
R('''  return'<div class="exlayp" role="dialog" aria-label="Layers">'+
    tg("ict",''','''  const I=pt==="zn"?"":tg("ict",''')
R(''':"")+
    tg("zones","Zones from your rules"''',''':"");
  const Z=pt==="ict"?"":tg("zones","Zones from your rules"''')
R(''':"")+
    tg("drw","Drawings"''',''':"");
  const D=pt==="ict"||pt==="zn"?"":tg("drw","Drawings"''')
R('''(EXLAY.pos?exOpRow("posFill",chsOp("posFill",.2,0),0):"")+
    '</div>'}''','''(EXLAY.pos?exOpRow("posFill",chsOp("posFill",.2,0),0):"");
  return'<div class="exlayp" role="dialog" aria-label="'+(pt==="ict"?"ICT":pt==="zn"?"Zones":"Layers")+'">'+I+Z+D+'</div>'}''')

# ---- 5. the price-scale label lives in its own span now (was the button's first text node)
R('if(b)b.firstChild.nodeValue=exPsLabel()+" \\u25be";','if(b){const l=b.querySelector(".tbl");if(l)l.textContent=exPsLabel()}')

# ---- 6. state: the asset list is one more menu closed by the same rules as Layers / scale / more
R('if((S.exLay||S.exSc||S.exMore)&&!e.target.closest(".exlayw")){S.exLay=S.exSc=S.exMore=false;render()}','if((S.exLay||S.exSc||S.exMore||S.exAs)&&!e.target.closest(".exlayw")){S.exLay=S.exSc=S.exMore=S.exAs=false;render()}')
R('(S.exFocus||S.exLay||S.exSc||S.exMore)&&','(S.exFocus||S.exLay||S.exSc||S.exMore||S.exAs)&&')
R('{const f=S.exFocus;S.exLay=S.exSc=S.exMore=false;','{const f=S.exFocus;S.exLay=S.exSc=S.exMore=S.exAs=false;')
R('S.exLay=false;S.exSc=false;S.exMore=false}','S.exLay=false;S.exSc=false;S.exMore=false;S.exAs=false}')
R('  if(d.act==="exlay"){S.exLay=!S.exLay;S.exSc=false;S.exMore=false;render();return}',
  '''  if(d.act==="exlay"){S.exLay=S.exLay===true?false:true;S.exSc=false;S.exMore=false;S.exAs=false;render();return}
  if(d.act==="exict"){S.exLay=S.exLay==="ict"?false:"ict";S.exSc=false;S.exMore=false;S.exAs=false;render();return}
  if(d.act==="exzn"){S.exLay=S.exLay==="zn"?false:"zn";S.exSc=false;S.exMore=false;S.exAs=false;render();return}
  if(d.act==="exas"){S.exAs=!S.exAs;S.exLay=false;S.exSc=false;S.exMore=false;render();return}
  if(d.act==="exundo"){dkUndo();return}''')
R('  if(d.act==="exsc"){S.exSc=!S.exSc;S.exLay=false;S.exMore=false;','  if(d.act==="exsc"){S.exSc=!S.exSc;S.exLay=false;S.exMore=false;S.exAs=false;')
R('  if(d.act==="exmore"){S.exMore=!S.exMore;S.exLay=false;S.exSc=false;','  if(d.act==="exmore"){S.exMore=!S.exMore;S.exLay=false;S.exSc=false;S.exAs=false;')
R('EX.sym=d.exsym;try{localStorage.setItem("sfpExSym",EX.sym)}catch(x){}render();return}','EX.sym=d.exsym;S.exAs=false;try{localStorage.setItem("sfpExSym",EX.sym)}catch(x){}render();return}')

# ---- 7. CSS (spec "Buttons": surface.2, border.strong, radius 8, hover +4% white, active accent.soft / accent, 2 px accent focus ring; sizes from the board)
CSS=r'''
/* ---------- MARKET DESK M7: toolbar row as separate cards (board-Desk-1440) ---------- */
.exw2 .extb{display:flex;align-items:center;flex-wrap:wrap;gap:8px;row-gap:6px;min-height:48px}
.extb>*{flex:none}
.tbb,.tbi,.tba,.tbfo{box-sizing:border-box;display:flex;align-items:center;border:1px solid var(--line2);border-radius:8px;background:var(--soft);color:var(--ink);font:inherit;font-size:13px;font-weight:500;cursor:pointer;white-space:nowrap;padding:0}
.tbb{gap:7px;height:40px;padding:0 12px}
.tbi{justify-content:center;width:40px;height:40px;font-size:16px;color:var(--ink2)}
.tba{gap:10px;width:176px;height:48px;padding:0 12px;text-align:left}
.tbas{display:flex;flex-direction:column;align-items:flex-start;line-height:1.2;flex:1;min-width:0}.tbas b{font-size:14px;font-weight:700}.tbas small{font-size:11px;color:var(--mut);font-weight:400}
.tbfo{justify-content:center;width:48px;height:48px;color:var(--ink2)}
.tbb:hover,.tbi:hover,.tba:hover,.tbfo:hover{background:color-mix(in srgb,#fff 4%,var(--soft))}
.tbb.on,.tbi.on,.tba.on{background:var(--accs);color:var(--acc);border-color:transparent}
.tbb:focus-visible,.tbi:focus-visible,.tba:focus-visible,.tbfo:focus-visible,.tbtf button:focus-visible,.exasr:focus-visible{outline:2px solid var(--acc);outline-offset:1px}
.tbb svg,.tbi svg,.tba svg,.tbfo svg{flex:none;display:block}
.tbtf{box-sizing:border-box;display:flex;align-items:center;gap:2px;height:34px;padding:4px 5px;border:1px solid var(--line2);border-radius:8px;background:var(--soft)}
.tbtf button{height:24px;min-width:32px;padding:0 6px;border:0;border-radius:6px;background:transparent;color:var(--ink2);font:inherit;font-size:12.5px;font-weight:500;cursor:pointer}
.tbtf button:hover{background:color-mix(in srgb,#fff 4%,var(--soft))}
.tbtf button.on{background:var(--accf);color:#fff;font-weight:600}
.exw2 .extb .exnote{flex:1 1 0;min-width:0}
.exslots:empty{display:none}.tbr{margin-left:auto}
.exas{width:260px}.exasr{min-height:34px}.exasr.on{background:var(--accs)}.exasr .exasn{flex-direction:row;align-items:center;gap:6px;font-weight:600}
.exasr .dot{display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--line2);margin:0;flex:none}.exasr .dot.ny{background:var(--red)}.exasr .dot.ld{background:var(--teal)}
.exasr .exst{font-style:normal;color:var(--star);font-size:12px}
.exbt2{font-style:normal;font-size:10.5px;font-weight:700;padding:1px 7px;border-radius:999px}.exbt2.lg{background:var(--accs);color:var(--acc)}.exbt2.sh{background:var(--loss);color:var(--los)}
.tblay .exlayp{left:auto;right:0}
@container (max-width:1180px){.tbb .tbl.tbx{display:none}}
'''
R('</style>\n','/* MARKET DESK M7 */'+CSS+'</style>\n')
R('@media (max-width:1440px){.extb .exb .exbt{display:none}}\n','')
open(P,'w').write(s)
print('M7 applied; sha256',hashlib.sha256(s.encode()).hexdigest())

"""M11 (F0 §5 row M11, F6): the Chart tab's right panel becomes a shell with three tabs, Context · Drawings · Layers, as on board-Desk-1440;
its collapsed 40 px strip (M6) gains the three tabs' short forms; the M6 "Panels" button retires into the tab bar's collapse chevron.
Applies to app/market-desk.html only. Base: M10d bb30643 (e3d1835b...). Asserts the base SHA, refuses to run twice, every replacement is
exact-count; any miss stops the script. Prints the result SHA.

What changes (Chart tab right column only; same box in all 8 collapse states, so the chart's plot size is unchanged):
  1 The open panel (S.exSide true) = a tab bar (Context, Drawings, Layers, then the collapse chevron, data-act="exside" as before) over one
    tab panel. The active tab is remembered under its own key sfpExRTab (ctx / drw / lay; first launch: Context).
    - Context: the panel's existing content, unchanged and built by the same code: Session (rules), Be active this week, Zones (the All zones
      list, #exZones) and the starred-assets note. M12 / M13 replace it with the Market Context, ICT Everything and Sessions cards (T-14:
      the tab shows only what exists today; nothing new is invented for it).
    - Drawings: the stored drawings (DK.drw, the "drawings" collection, read only) of the chart's asset, in stored order: a colour swatch
      painted through the U4 rule (u4(), the colour the chart paints), the tool's name (DT) and the drawing's own label text. A row's main
      button jumps to the drawing and selects it: drawings are stored per asset with times and prices only (no timeframe field), so the
      chart keeps its timeframe when that timeframe's candles reach the drawing, else switches to the nearest timeframe whose candles do
      (exSetTf, as the toolbar's timeframe buttons); then, if the drawing's time span is not in view, the time scale is scrolled to it
      (timeScale().setVisibleLogicalRange, the drawing's times placed by the existing drwL; view only, no drawing or stored value
      changes); then drwSel, as a click on it. In Replay the row only selects. The bin deletes it (drwSel then drwDelete, as selecting it
      and pressing Del: dkSnap + dkDrop, toast, Cmd+Z undoes). With drawings hidden (Layers / rail eye) the rows have no actions and the
      existing Drawings switch (data-exlay="drw") is shown instead. A 1 s check (as M10's workflow) refreshes the list and the strip count,
      only when a signature of the drawings (DRW.ver), the selection, the hide flag, the asset or the timeframe changed. Positions (the
      "positions" collection) are not listed. Per-drawing show/hide is not built (it would need a new stored flag; deferred, PLAN.md).
    - Layers: exLayHtml(), the same function and controls as the old toolbar Layers pop-up, laid out in the panel (role group). F0 §5
      "Layers moved": the toolbar Layers icon (kept, same button, same keyboard access) now opens the right panel at the Layers tab, the
      strip's path (expanding the panel if collapsed), so there is one live copy of the Layers controls; the pop-up (S.exLay===true) and
      its one CSS rule (.tblay .exlayp) are removed. Its one text change: "Every zone, listed in Panels > Zones" -> "Context > Zones" (Panels
      is gone). The toolbar ICT and Zones menus are unchanged; when one of them and the tab show at once, an opacity slider's % label
      updates in both.
  2 The collapsed strip (S.exSide false): expand (as before), then Context, Drawings (with the count of the asset's drawings) and Layers;
    each opens the panel at that tab (sfpExSide + sfpExRTab). Today's Focus (M13) and the vertical weekly bias (M12 Market Context) are not
    added yet (T-14: no feature behind them in this panel yet).
  3 Panels toggle retired: no "Panels" label or floating button left; `]`, data-act="exside" and sfpExSide keep their meaning (T-14).
CSS: one new <style> block "MARKET DESK M11", every rule rooted at .exw2 .exrpn / .exw2 .exside.exstrip, tokens only. The panel's class is
exrpn: .exrp is the Replay bar's (unscoped, absolute), so the panel must not carry it. Every class M11 adds is new to the file.
Not changed: stored data and schemas, every existing storage key's meaning, LWC 4.1.3, drawing engine and geometry, session rules, ICT,
Zones, Replay, price scale, opacity, live feed, positions, backup, the left column, the toolbar (but the Layers icon's target), the bottom
panel, the other six tabs.
"""
import sys,hashlib
P='app/market-desk.html'
BASE='e3d1835b19d8b02c6abba59631f859825b24538bfdc1685a503b59d1e76ee045'
raw=open(P,'rb').read(); s=raw.decode('utf-8')
if 'MARKET DESK M11' in s: sys.exit('M11 already applied')
if hashlib.sha256(raw).hexdigest()!=BASE: sys.exit('base SHA mismatch: expected '+BASE+', found '+hashlib.sha256(raw).hexdigest())
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: sys.exit(f'expected {n} x {a[:100]!r}, found {c}')
    s=s.replace(a,b)

# ---- CSS: its own <style> block after the existing one (the M10 block stays the last rules of the first sheet)
CSS='''<style>
/* MARKET DESK M11: right panel shell (Context / Drawings / Layers tabs) and its collapsed strip (board-Desk-1440, spec §5 and §7) */
.exw2 .exside.exrpn{padding:0;gap:0;overflow:hidden}
.exw2 .exrpn .exrt{flex:none;display:flex;align-items:flex-end;gap:4px;padding:8px 8px 0;border-bottom:1px solid var(--line)}
.exw2 .exrpn .exrtb{position:relative;flex:none;height:34px;padding:0 12px;border:0;border-radius:7px 7px 0 0;background:transparent;color:var(--ink2);font:inherit;font-size:13px;font-weight:500;cursor:pointer;white-space:nowrap}
.exw2 .exrpn .exrtb:hover{color:var(--ink)}
.exw2 .exrpn .exrtb.on{background:var(--accs);color:var(--acc);font-weight:600}
.exw2 .exrpn .exrtb.on::after{content:"";position:absolute;left:0;right:0;bottom:-1px;height:2px;background:var(--acc)}
.exw2 .exrpn .exrtb:focus-visible,.exw2 .exrpn .exds:focus-visible,.exw2 .exrpn .exdx:focus-visible{outline:2px solid var(--acc);outline-offset:-2px}
.exw2 .exrpn .exrt .exsx{position:static;align-self:center;flex:none;width:26px;height:26px;margin:0 0 4px auto;z-index:auto}
.exw2 .exrpn .exrpb{flex:1 1 auto;min-height:0;overflow:auto;padding:8px 10px;display:flex;flex-direction:column;gap:6px}
.exw2 .exrpn .exlayt{position:static;width:auto;max-height:none;overflow:visible;border:0;border-radius:0;box-shadow:none;background:none;padding:0;z-index:auto}
.exw2 .exrpn .exdlc{margin:0 0 2px;font-size:12px}
.exw2 .exrpn .exdlu{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:2px}
.exw2 .exrpn .exdr{display:flex;align-items:center;gap:2px;border-radius:8px}
.exw2 .exrpn .exdr.on{background:var(--sel)}
.exw2 .exrpn .exds{flex:1 1 auto;min-width:0;display:flex;align-items:center;gap:10px;min-height:32px;padding:4px 8px;border:0;border-radius:8px;background:none;color:var(--ink);font:inherit;font-size:12.5px;text-align:left}
.exw2 .exrpn button.exds{cursor:pointer}
.exw2 .exrpn button.exds:hover{background:var(--soft)}
.exw2 .exrpn .exdr.on button.exds:hover{background:none}
.exw2 .exrpn .exdsw{flex:none;width:10px;height:10px;border-radius:3px}
.exw2 .exrpn .exdnm{display:flex;flex-direction:column;min-width:0;line-height:1.3}
.exw2 .exrpn .exdnm small{font-size:11.5px;color:var(--mut);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.exw2 .exrpn .exdx{flex:none;width:28px;height:28px;display:grid;place-items:center;padding:0;border:0;border-radius:7px;background:none;color:var(--ink2);cursor:pointer}
.exw2 .exrpn .exdx:hover{background:var(--soft);color:var(--dn)}
.exw2 .exrpn .exdx svg{display:block}
.exw2 .exside.exstrip .exrsd{display:block;flex:none;width:22px;height:1px;margin:4px 0;background:var(--line)}
.exw2 .exside.exstrip .exrs{position:relative;flex:none;width:30px;height:30px;display:grid;place-items:center;padding:0;border:0;border-radius:7px;background:none;color:var(--ink2);cursor:pointer;font:inherit}
.exw2 .exside.exstrip .exrs:hover{background:var(--accs);color:var(--ink)}
.exw2 .exside.exstrip .exrs:focus-visible{outline:2px solid var(--acc);outline-offset:1px}
.exw2 .exside.exstrip .exrs svg{display:block}
.exw2 .exside.exstrip .exrsn{position:absolute;right:-3px;top:-2px;min-width:14px;height:13px;padding:0 3px;box-sizing:border-box;border-radius:7px;background:var(--accf);color:var(--onacc);font-size:10px;font-weight:700;line-height:13px;text-align:center;font-variant-numeric:tabular-nums}
@media(max-width:860px){.exw2 .exside.exstrip .exrsd{width:1px;height:22px;margin:0 4px}}
/* END MARKET DESK M11 */
</style>
</head>'''
R('</style>\n</head>','</style>\n'+CSS)

# ---- the active tab, remembered under its own key (first launch: Context)
R('try{S.exSide=localStorage.getItem("sfpExSide")!==""}catch(e){}\n',
  'try{S.exSide=localStorage.getItem("sfpExSide")!==""}catch(e){}\n'
  '/* MARKET DESK M11: the right panel\'s tab (Context / Drawings / Layers), its own key */\n'
  'try{S.exRTab=localStorage.getItem("sfpExRTab")}catch(e){}if(S.exRTab!=="drw"&&S.exRTab!=="lay")S.exRTab="ctx";\n')

# ---- execHtml: the open panel's content becomes the Context tab; the shell and the strip are built by exRpHtml / exRsHtml
R('''    sd='<aside class="exside" aria-label="Panels"><button type="button" class="exsx" data-act="exside" aria-expanded="true" aria-label="Collapse the right panel" title="Collapse the right panel (])">'+exIp("rc")+'</button><details data-exsec="ses"''',
  '''    sd='<details data-exsec="ses"''')
R('''      (starred?"":'<p class="m" style="font-size:12px">Star assets on the Week page to get quick chips for them.</p>')+'</aside>'}''',
  '''      (starred?"":'<p class="m" style="font-size:12px">Star assets on the Week page to get quick chips for them.</p>');sd=exRpHtml(sd)/* MARKET DESK M11: that content is the Context tab */}''')
R('''  else sd='<aside class="exside exstrip" aria-label="Panels (collapsed)"><button type="button" class="exsx" data-act="exside" aria-expanded="false" aria-label="Expand the right panel" title="Expand the right panel (])">'+exIp("rx")+'</button></aside>';''',
  '''  else sd=exRsHtml();''')

# ---- Layers: the pointer to the zone list names the Context tab (the "Panels" column is gone)
R('"Every zone, listed in Panels › Zones"','"Every zone, listed in Context › Zones"')
# ---- F0 §5 "Layers moved": the toolbar Layers icon opens the right panel at the Layers tab (the strip's path); no second, pop-up copy
R(''''<div class="exlayw tblay"><button type="button" class="tbi'+(S.exLay===true?" on":"")+'" data-act="exlay" aria-haspopup="dialog" aria-expanded="'+(S.exLay===true)+'" aria-label="Layers" title="Layers">'+exIt("layers",16)+'</button>'+(S.exLay===true?exLayHtml():"")+'</div>'+''',
  ''''<div class="exlayw tblay"><button type="button" class="tbi'+(S.exSide&&S.exRTab==="lay"?" on":"")+'" data-act="exlay" aria-label="Layers" title="Layers (right panel)">'+exIt("layers",16)+'</button></div>'+''')
R('  if(d.act==="exlay"){S.exLay=S.exLay===true?false:true;S.exSc=false;S.exMore=false;S.exAs=false;render();return}\n',
  '  if(d.act==="exlay"){S.exLay=false;S.exSc=false;S.exMore=false;S.exAs=false;exRtSet("lay",true);return}/* MARKET DESK M11: the right panel\'s Layers tab */\n')
# the pop-up's own placement rule (it was the only .exlayp inside .tblay) has nothing left to style
R('\n.tblay .exlayp{left:auto;right:0}\n','\n')
# an opacity slider's % label: every copy of it (toolbar menu and Layers tab can show at once); same value, same handler otherwise
R('const sp=document.querySelector(\'[data-exopv="\'+k+\'"]\');if(sp)sp.textContent=Math.round(v*100)+"%";',
  'document.querySelectorAll(\'[data-exopv="\'+k+\'"]\').forEach(sp=>{sp.textContent=Math.round(v*100)+"%"});')

# ---- the shell, the Drawings list and the strip
JS=r'''
/* MARKET DESK M11: right panel shell. Tabs: Context (the panel's existing content), Drawings (the asset's stored drawings, read only;
   actions = the existing select / delete paths), Layers (exLayHtml, as the toolbar menu). Collapsed: the M6 strip + the tabs' short forms. */
const EX_RT=[["ctx","Context"],["drw","Drawings"],["lay","Layers"]];
const EXR_P={ctx:'<circle cx="8" cy="8" r="5.8"/><circle cx="8" cy="8" r="3"/><circle cx="8" cy="8" r=".8" fill="currentColor"/>',drw:DT_ICB.trend,lay:EXT_P.layers};
const exDrwRows=()=>Object.values(DK.drw||{}).filter(d=>d&&d.sym===EX.sym&&DT[d.type]);
const exRsTip=(k,n)=>k==="drw"?"Drawings · "+n+" on "+EX.sym:k==="ctx"?"Context":"Layers";
let EXDL="";
function exDrwHtml(){const L=exDrwRows(),H=DRW.hosts.ex,sel=H&&H.sel,hid=DRW.hide;
  if(!L.length)return'<p class="m exdlc">No drawings on '+esc(EX.sym)+'. Draw with the tools on the left of the chart.</p>';
  return'<p class="m exdlc">'+L.length+' drawing'+(L.length>1?"s":"")+' on '+esc(EX.sym)+(hid?' · hidden on the chart':"")+'</p>'+
    (hid?'<button type="button" class="exlr" role="switch" aria-checked="false" data-exlay="drw"><span>Drawings<small>Show them on the chart</small></span><i class="sw" aria-hidden="true"></i></button>':"")+
    '<ul class="exdlu" aria-label="Drawings on '+esc(EX.sym)+'">'+L.map(d=>{const nm=DT[d.type][0],tx=String(d.text||"").trim(),on=!hid&&sel===d.id,
      b='<i class="exdsw" style="background:'+esc(u4(d.color||DT_COL[d.type]||"#2962ff"))+'" aria-hidden="true"></i><span class="exdnm">'+esc(nm)+(tx?'<small>'+esc(tx)+'</small>':"")+'</span>';
      return'<li class="exdr'+(on?" on":"")+'">'+(hid?'<span class="exds">'+b+'</span>':'<button type="button" class="exds" data-exdsel="'+esc(d.id)+'" aria-pressed="'+on+'" title="Show on the chart and select">'+b+'</button><button type="button" class="exdx" data-exddel="'+esc(d.id)+'" aria-label="Delete '+esc(nm+(tx?" "+tx:""))+'" title="Delete (⌘Z undoes)">'+drwIconB("trash")+'</button>')+'</li>'}).join("")+'</ul>'}
function exRpHtml(ctx){const t=S.exRTab;let body;
  if(t==="drw"){EXDL=exDrwHtml();body='<div id="exDrwL" class="exdl">'+EXDL+'</div>'}
  else if(t==="lay")body=exLayHtml().replace('<div class="exlayp" role="dialog" aria-label="Layers">','<div class="exlayp exlayt" role="group" aria-label="Layers">');
  else body=ctx;
  return'<aside class="exside exrpn" aria-label="Right panel"><div class="exrt" role="tablist" aria-label="Right panel">'+EX_RT.map(([k,l])=>'<button type="button" role="tab" id="exrt-'+k+'" class="exrtb'+(t===k?" on":"")+'" aria-selected="'+(t===k)+'" aria-controls="exrpb" data-exrt="'+k+'">'+l+'</button>').join("")+
    '<button type="button" class="exsx" data-act="exside" aria-expanded="true" aria-label="Collapse the right panel" title="Collapse the right panel (])">'+exIp("rc")+'</button></div>'+
    '<div class="exrpb" id="exrpb" role="tabpanel" aria-labelledby="exrt-'+t+'">'+body+'</div></aside>'}
function exRsHtml(){const n=exDrwRows().length;
  return'<aside class="exside exstrip" aria-label="Right panel (collapsed)"><button type="button" class="exsx" data-act="exside" aria-expanded="false" aria-label="Expand the right panel" title="Expand the right panel (])">'+exIp("rx")+'</button><i class="exrsd" aria-hidden="true"></i>'+
    EX_RT.map(([k])=>'<button type="button" class="exrs" data-exrs="'+k+'" aria-label="'+exRsTip(k,n)+'" title="'+exRsTip(k,n)+'">'+exI(EXR_P[k],16)+(k==="drw"?'<span class="exrsn" data-exdn'+(n?"":" hidden")+'>'+n+'</span>':"")+'</button>').join("")+'</aside>'}
function exRtSet(k,open){if(!EX_RT.some(x=>x[0]===k))return;S.exRTab=k;try{localStorage.setItem("sfpExRTab",k)}catch(x){}if(open&&!S.exSide){S.exSide=true;try{localStorage.setItem("sfpExSide","1")}catch(x){}}render()}
function exDrwSel(id){const H=DRW.hosts.ex;if(!H||DRW.hide||!DK.drw[id]||DK.drw[id].sym!==EX.sym)return;drwSel(H,id);exDrwLive(true)}
/* jump to a drawing (spec §5), view only. A drawing stores times and prices, no timeframe: the chart keeps its timeframe when that
   timeframe's candles reach the drawing, else takes the nearest one whose candles do (exSetTf, as the timeframe buttons); then scrolls the
   time scale to the drawing's span if it is out of view (its times placed by drwL, as the chart draws it) and selects it (drwSel) */
const exDrwSpan=d=>{const T=[d.t1,d.t2].filter(v=>typeof v==="number"&&isFinite(v));return T.length?[Math.min(...T),Math.max(...T)]:null};
function exDrwTf(sp){const D=DK.data[EX.sym];if(!sp||!D)return EX.tf;const K=Object.keys(EX_TF),i=K.indexOf(EX.tf),has=k=>{const r=exRows(D,k);return!!(r&&r.length&&sp[1]>=r[0][0])};
  if(has(EX.tf))return EX.tf;for(let j=1;j<K.length;j++)for(const k of [K[i+j],K[i-j]])if(k&&has(k))return k;return EX.tf}
function exDrwShow(sp){const ts=EX.chart.timeScale(),G={b:EX.bars,s:EX_TF[EX.tf][1],f:EX.fut||[]},l1=drwL(G,sp[0]),l2=drwL(G,sp[1]),r=ts.getVisibleLogicalRange();
  if(!isFinite(l1)||!isFinite(l2)||r&&l1>=r.from&&l2<=r.to)return;const df=exDefRange(EX.bars.length),w=r?r.to-r.from:df.to-df.from,z=l2-l1;
  if(z>w*.8){const p=Math.max(2,z*.1);ts.setVisibleLogicalRange({from:l1-p,to:l2+p})}else{const m=(l1+l2)/2;ts.setVisibleLogicalRange({from:m-w/2,to:m+w/2})}}
let EXJ=0;
function exDrwJump(id){const H=DRW.hosts.ex,d=DK.drw[id];if(!H||DRW.hide||!d||d.sym!==EX.sym)return;const sp=exDrwSpan(d);
  if(!sp||EX.rp||EX.rpPick){exDrwSel(id);return}/* a horizontal line has no time; Replay keeps its view */
  const tf=exDrwTf(sp),j=++EXJ,t0=Date.now();if(tf!==EX.tf){exSetTf(tf);render()}
  const go=()=>{if(j!==EXJ||S.view!=="exec"||EX.sym!==d.sym)return;
    if(!(EX.chart&&EX.bars.length&&EX.dkey.startsWith(EX.sym+"|"+EX.tf+"|"))){if(Date.now()-t0<4000){setTimeout(go,60);return}}else try{exDrwShow(sp)}catch(x){}
    exDrwSel(id)};go()}
function exDrwDel(id){const H=DRW.hosts.ex;if(!H||DRW.hide||!DK.drw[id]||DK.drw[id].sym!==EX.sym)return;drwSel(H,id);drwDelete(H);exDrwLive(true)}
/* keeps the Drawings list and the strip's count in step with the drawings, the selection and the hide flag (checked each second, as M10's
   workflow; rebuilt only when that signature changed, as mdFlowLive) */
let EXDS="";
function exDrwLive(force){if(S.view!=="exec")return;const H=DRW.hosts.ex,sig=[DRW.ver,H&&H.sel,DRW.hide,EX.sym,EX.tf].join("|");if(!force&&sig===EXDS)return;const n=exDrwRows().length;
  document.querySelectorAll("#main [data-exdn]").forEach(e=>{if(e.textContent!==String(n))e.textContent=String(n);e.hidden=!n});
  const sb=document.querySelector('#main [data-exrs="drw"]');if(sb){const t=exRsTip("drw",n);if(sb.title!==t){sb.title=t;sb.setAttribute("aria-label",t)}}
  const box=document.getElementById("exDrwL");if(!box){EXDS=sig;return}if(!force&&(document.hidden||box.contains(document.activeElement)))return;EXDS=sig;const h=exDrwHtml();if(h===EXDL)return;EXDL=h;box.innerHTML=h}
setInterval(()=>exDrwLive(false),1000);
'''
R('\nasync function exMount(){',JS+'async function exMount(){')

# ---- clicks: tabs, strip items, Drawings rows
R('  if(d.act==="exside"){S.exSide=!S.exSide;try{localStorage.setItem("sfpExSide",S.exSide?"1":"")}catch(x){}render();return}\n',
  '  if(d.act==="exside"){S.exSide=!S.exSide;try{localStorage.setItem("sfpExSide",S.exSide?"1":"")}catch(x){}render();return}\n'
  '  /* MARKET DESK M11: right panel tabs, strip items, Drawings rows */\n'
  '  if(d.exrt){exRtSet(d.exrt,false);return}\n  if(d.exrs){exRtSet(d.exrs,true);return}\n  if(d.exdsel){exDrwJump(d.exdsel);return}\n  if(d.exddel){exDrwDel(d.exddel);return}\n')

for bad in ['aria-label="Panels','listed in Panels','S.exLay===true','class="exside exrp"','.exrp{padding:0']:
    if bad in s: sys.exit('left over: '+bad)
out=s.encode('utf-8'); open(P,'wb').write(out)
print('M11 applied:',hashlib.sha256(out).hexdigest())

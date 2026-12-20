#!/usr/bin/env python3
"""MARKET DESK M28 (DECISIONS T-41): the long / short (risk reward) tool is calmer and easier to use.
- Tarun (20 Dec): "risk reward tool is not that ergonomic, it is snappier and not easy to use".
- Found in the code: a press that only meant to select a position already moved it (no drag threshold); the entry snapped to a candle's
  open/high/low/close from 40 px away when the magnet was on; dragging the stop or target past the entry froze it; the box was only
  50 px wide, with 5 px handles; there was no way to type an exact price; and the stop could only be set after placing.
- Now:
  * Place: press at the entry and drag to the stop, then let go (target at 2R, as before). A plain click still places the default
    (stop 1.5 x the recent candle size, target 2R).
  * The magnet pulls the entry, stop and target only from 10 px (other drawings keep 40 px).
  * A press must move 4 px before anything moves (all drawings), so selecting never nudges.
  * Dragging the stop or target past the entry stops one tick short of it instead of freezing.
  * Drag redraws are paced to the screen's frames.
  * The box is at least 110 px wide; handles have a 12 px grab area; the lines' grab band is 16 px.
  * The selection bar shows Entry, Stop and Target boxes to type exact prices, and 1R / 1.5R / 2R / 3R buttons that put the target
    there. A wrong-side price is refused with a message.
- Stored positions keep the same fields; R, lots and outcome come from the same code (dkOutcome, dkKeepRes).
Run from the repo root after M27: python3 design/build/m28_rr_tool.py
"""
import hashlib, sys

P = 'app/market-desk.html'
BASE = 'd718b7722bf15c11f831b39ca4d8febb48b7f6f79398bef55fad9492bfb01787'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK M28' in s: sys.exit('M28 already applied')
if hashlib.sha256(raw).hexdigest() != BASE: sys.exit('base SHA mismatch: found ' + hashlib.sha256(raw).hexdigest())


def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('expected %d match(es), found %d for: %s' % (n, c, a[:100]))
    s = s.replace(a, b)


END27 = '/* END MARKET DESK M27 */\n'
R(END27, END27 +
  '/* MARKET DESK M28 (T-41): the long / short selection bar\'s price boxes and R buttons */\n'
  '.drwbar .rr{display:inline-flex;align-items:center;gap:6px;flex-wrap:nowrap}\n'
  '.drwbar .rr .rrf{display:inline-flex;align-items:center;gap:4px;color:var(--ink2);font-size:11.5px}\n'
  '.drwbar .rr .rrf input{width:86px;font-variant-numeric:tabular-nums;padding:3px 5px}\n'
  '.drwbar .rr .rrq{display:inline-flex;gap:2px}\n'
  '.drwbar .rr .rrq .btn{min-height:24px;padding:0 6px;font-size:11.5px}\n'
  '.drwbar .rr .rrq .btn.on{background:var(--acc);border-color:var(--acc);color:var(--onacc)}\n'
  '/* END MARKET DESK M28 */\n')

# magnet radius per call (positions use 10 px)
R('function drwPt(H,G,x,y,free){', 'function drwPt(H,G,x,y,free,rad){')
R('if(d<40&&(!best||d<best.d))best={v,d}', 'if(d<(rad||40)&&(!best||d<best.d))best={v,d}')

# wider box, bigger grab areas
R('pfs=pf===.2?".27":pfa,x2=Math.max(xe??x1,x1+50)', 'pfs=pf===.2?".27":pfa,x2=Math.max(xe??x1,x1+110)')
R('''y1="'+y+'" y2="'+y+'" stroke="transparent" stroke-width="12"/>';
  s+=drwTag(x2+6,ye,''', '''y1="'+y+'" y2="'+y+'" stroke="transparent" stroke-width="16"/>';
  s+=drwTag(x2+6,ye,''')
R('if(!t.lock)s+=drwHd(H,t,"tp",cx,yt,"#089981")+drwHd(H,t,"sl",cx,ys,"#f23645")+drwHd(H,t,"move",x1,ye,H.ink);',
  'if(!t.lock)s+=drwPosHd(H,t,"tp",cx,yt,"#089981")+drwPosHd(H,t,"sl",cx,ys,"#f23645")+drwPosHd(H,t,"move",x1,ye,H.ink);')
R('function drwPosSvg(H,G,t){',
  '/* MARKET DESK M28: a position handle with a 12 px grab area under the 5 px dot */\n'
  'function drwPosHd(H,t,k,x,y,c){return\'<circle class="pt" data-did="\'+t.id+\'" data-k="\'+k+\'" cx="\'+x+\'" cy="\'+y+\'" r="12" fill="transparent" stroke="none"/>\'+drwHd(H,t,k,x,y,c)}\n'
  'function drwPosSvg(H,G,t){')

# place: press at the entry, drag to the stop
R('''if(t==="long"||t==="short"){const dir=t==="long"?1:-1,r=1.5*drwAtr(G),t0=G.T(x,true),p=q.p,id=drwId("p");dkSnap(id);''',
  '''if(t==="long"||t==="short"){const dir=t==="long"?1:-1,r=1.5*drwAtr(G),t0=G.T(x,true),p=(drwPt(H,G,x,y,false,10)||q).p,id=drwId("p");dkSnap(id);''')
R('''mist:[],note:"",made:Date.now()});dkKeepRes(DK.pos[id]);drwTool(H,"");drwSel(H,id);return}''',
  '''mist:[],note:"",made:Date.now()});dkKeepRes(DK.pos[id]);drwTool(H,"");drwSel(H,id);H.place={id,x0:x,y0:y,moved:false};H.a.lock(true);return}''')

# move: placing, threshold, clamp
R('function drwMove(H,e){const G=(H.draft||H.drag)&&drwGeo(H);if(!G)return;const [x,y]=drwLocal(H,e);',
  'function drwMove(H,e){const G=(H.draft||H.drag||H.place)&&drwGeo(H);if(!G)return;const [x,y]=drwLocal(H,e);\n'
  '  if(H.place){const P=H.place,d=DK.pos[P.id];if(!d){H.place=null;return}if(!P.moved&&Math.hypot(x-P.x0,y-P.y0)<5)return;const p=G.P(y);if(p==null)return;P.moved=true;/* MARKET DESK M28 */\n'
  '    const r=Math.max(Math.pow(10,-G.dec),Math.abs(p-d.entry));d.sl=dkRd(d.sym,d.entry-d.dir*r);d.tp=dkRd(d.sym,d.entry+d.dir*2*r);DRW.ver++;drwRender(H);return}')
R('const g=H.drag;if(!g)return;const d=g.d,c=g.c,s=d.sym,p=G.P(y);if(p==null)return;g.moved=true;',
  'const g=H.drag;if(!g)return;if(!g.moved&&Math.hypot(x-g.x0,y-g.y0)<4)return;/* MARKET DESK M28: no move before 4 px */const d=g.d,c=g.c,s=d.sym,p=G.P(y);if(p==null)return;g.moved=true;')
R('if(dkIsPos(d)){if(g.k==="tp"){if((p-d.entry)*d.dir>0)d.tp=dkRd(s,p)}else if(g.k==="sl"){if((d.entry-p)*d.dir>0)d.sl=dkRd(s,p)}',
  'if(dkIsPos(d)){if(g.k==="tp"||g.k==="sl"){const tk=Math.pow(10,-G.dec),q=drwPt(H,G,x,y,false,10),v=q?q.p:p,sg=g.k==="tp"?1:-1;d[g.k]=dkRd(s,(v-d.entry)*sg*d.dir>=tk?v:d.entry+sg*d.dir*tk)}')

# up: finish placing
R('function drwUp(H,e){if(H.draft&&H.down){',
  'function drwUp(H,e){if(H.pm){const ev=H.pm;H.pm=null;cancelAnimationFrame(H.raf);H.raf=0;drwMove(H,ev)}/* MARKET DESK M28 */\n'
  '  if(H.place){const P=H.place,d=DK.pos[P.id];H.place=null;H.a.lock(false);if(d&&P.moved){d.res=null;dkPut(d);dkKeepRes(d)}drwBar(H);drwRender(H,true);return}\n'
  '  if(H.draft&&H.down){')
R('if(H.a.onPosEdit&&dkIsPos(d))H.a.onPosEdit(d,true);drwRender(H,true)}',
  'if(H.a.onPosEdit&&dkIsPos(d))H.a.onPosEdit(d,true);if(dkIsPos(d))drwBar(H);drwRender(H,true)}')
R('if(H.draft){H.draft=null;H.phase=0;H.down=false;H.a.lock(false)}if(H.tool)drwTool(H,"");',
  'if(H.draft){H.draft=null;H.phase=0;H.down=false;H.a.lock(false)}if(H.place){H.place=null;H.a.lock(false)}if(H.tool)drwTool(H,"");')

# frame-paced moves
R('addEventListener("pointermove",e=>{if(H.draft||H.drag)drwMove(H,e)});',
  'addEventListener("pointermove",e=>{if(!(H.draft||H.drag||H.place))return;H.pm=e;if(!H.raf)H.raf=requestAnimationFrame(()=>{H.raf=0;const ev=H.pm;H.pm=null;if(ev&&(H.draft||H.drag||H.place))drwMove(H,ev)})});/* MARKET DESK M28 */')

# selection bar: exact prices and R buttons
R('''el.innerHTML=(pos?'<b>'+(o.dir>0?"Long":"Short")+' position</b>':''',
  '''el.innerHTML=(pos?'<b>'+(o.dir>0?"Long":"Short")+' position</b>'+drwRrHtml(o):''')
R('function drwOpHtml(o){',
  '/* MARKET DESK M28: type the entry, stop and target; put the target at 1, 1.5, 2 or 3R */\n'
  'function drwRrHtml(o){const st=Math.pow(10,-dkDec(o.sym)),risk=Math.abs(o.entry-o.sl),rr=risk?Math.abs(o.tp-o.entry)/risk:0,dis=o.lock?" disabled":"";\n'
  '  const f=(k,l)=>\'<label class="rrf"><span>\'+l+\'</span><input type="number" step="\'+st+\'" value="\'+dkP(o.sym,o[k])+\'" data-drr="\'+k+\'"\'+dis+\' aria-label="\'+l+\' price"></label>\';\n'
  '  return\'<span class="rr">\'+f("entry","Entry")+f("sl","Stop")+f("tp","Target")+\'<span class="rrq" role="group" aria-label="Target at">\'+[1,1.5,2,3].map(m=>\'<button type="button" class="btn sm\'+(Math.abs(rr-m)<.005?" on":"")+\'" data-drq="\'+m+\'" aria-pressed="\'+(Math.abs(rr-m)<.005)+\'"\'+dis+\'>\'+m+\'R</button>\').join("")+\'</span></span>\'}\n'
  'function drwRrSet(H,o,k,v){const c={entry:o.entry,sl:o.sl,tp:o.tp};c[k]=dkRd(o.sym,v);const L=o.dir>0;\n'
  '  if(!((c.entry-c.sl)*o.dir>0)){H.a.toast("The stop has to be "+(L?"below":"above")+" the entry on a "+(L?"long":"short"));return false}\n'
  '  if(!((c.tp-c.entry)*o.dir>0)){H.a.toast("The target has to be "+(L?"above":"below")+" the entry on a "+(L?"long":"short"));return false}\n'
  '  dkSnap(o.id);Object.assign(o,c);o.res=null;dkPut(o);dkKeepRes(o);DRW.ver++;return true}\n'
  'function drwOpHtml(o){')
R('''  if(e.type!=="click"||!b)return;
  if(b.hasAttribute("data-dbo")){H.opOpen=!H.opOpen;H.opFor=o.id}''',
  '''  if(e.type==="change"&&e.target.matches("[data-drr]")&&dkIsPos(o)){const v=parseFloat(e.target.value);if(isFinite(v))drwRrSet(H,o,e.target.dataset.drr,v);drwBar(H);drwRender(H,true);return}/* MARKET DESK M28 */
  if(e.type!=="click"||!b)return;
  if(b.dataset.drq&&dkIsPos(o)){const r=Math.abs(o.entry-o.sl);if(r>0)drwRrSet(H,o,"tp",o.entry+o.dir*(+b.dataset.drq)*r)}
  else if(b.hasAttribute("data-dbo")){H.opOpen=!H.opOpen;H.opFor=o.id}''')

open(P, 'wb').write(s.encode('utf-8'))
print('M28 applied:', hashlib.sha256(s.encode('utf-8')).hexdigest())

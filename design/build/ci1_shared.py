#!/usr/bin/env python3
"""MARKET DESK CI1 (DECISIONS T-58): the shared pieces for the Chart tab's interactions (CI2 right-click menu, CI3 symbol search,
CI4 drawing selection). Nothing visible changes on its own: no menu, dialog or toolbar opens until a later milestone calls it.

Adds (CSS block `MARKET DESK CI1`, rooted at #mdLayer / .mdpop / .mddlg / .mdftb / .mdgrip, dark tokens only; JS block before the boot code):
- mdMenu   one context-menu / popover component (items, shortcuts column, separators, submenus, keyboard, viewport flip, closes on outside
           pointerdown / wheel / resize / blur / view change; Esc closes only the menu).
- mdDlg    one centred dialog shell (header + close, Esc, backdrop, focus restore); mdFtb.drag = the floating toolbar's grip drag (one move per frame).
- mdKeys   one keyboard registry matching e.code, with the typing guard, and the onLetter hook for "any other letter" (f, l, s are the page's own).
- exAt / exPxFmt / exLastPx   the chart point under the cursor, a price as the price scale writes it, the last close.
- the Chart tab's `contextmenu` calls MDX.chartMenu(e,at) / MDX.drawingMenu(e,id,at) when a later milestone defines them; with neither it is not touched.
- optional stored drawing fields hid, z, tfs, lw, ls, txt (and tpl, kept only): drwList / drwOne read them; drwPatch(H,id,fn,msg) changes a drawing through
  dkSnap (undoable) and dkPut (the usual save). A drawing without these fields is drawn byte for byte as before.
- slots `/* MD SLOT CI2|CI3|CI4 JS */` and `... CSS */`, each once.
Does not change: trading logic, sessions, ICT / Zones, the LWC workarounds, stored geometry, any existing key (the page's own keys run first and keep priority).
Run from the repo root on main 81b89a8 (after M43: perps, grouped Markets card, price history, every market from every tab, years of history): python3 design/build/ci1_shared.py
"""
import hashlib, sys

P = 'app/market-desk.html'
BASE = '77e941c59b5223c7b6f22ca2ac1858e4d45889356118179bb8e354d58d58781a'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK CI1' in s: sys.exit('CI1 already applied')
if hashlib.sha256(raw).hexdigest() != BASE: sys.exit('base SHA mismatch: found ' + hashlib.sha256(raw).hexdigest())


def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('expected %d match(es), found %d for: %s' % (n, c, a[:100]))
    s = s.replace(a, b)


CSS = open(__file__.replace('.py', '.css')).read()
JS = open(__file__.replace('.py', '.js')).read()

# ---------- CSS, after the M31 block (the last one) ----------
R('/* END MARKET DESK M31 */\n', '/* END MARKET DESK M31 */\n' + CSS)

# ---------- JS, after every other keydown listener on document (so theirs run first), before the boot code ----------
R('\n(async()=>{\n  fetch("calendar.json")', '\n' + JS + '\n(async()=>{\n  fetch("calendar.json")')

# ---------- drawings: hidden / timeframes / visual order (drwList) ----------
R('function drwList(H,sym){const L=[];if(DRW.hide)return L;for(const d of Object.values(DK.drw))if(d.sym===sym&&DT[d.type])L.push(d);',
  'function drwList(H,sym){const L=[];if(DRW.hide)return L;let zz=false;for(const d of Object.values(DK.drw))if(d.sym===sym&&DT[d.type]){/* MARKET DESK CI1: hid, tfs, z */if(d.hid||(H.id==="ex"&&Array.isArray(d.tfs)&&d.tfs.length&&d.tfs.indexOf(EX.tf)<0))continue;if(d.z!=null)zz=true;L.push(d)}if(zz)L.sort((a,b)=>(+a.z||0)-(+b.z||0));')

# ---------- drawings: line width, line style, text (drwOne) ----------
R('function drwOne(H,G,d,draft){const s=drwOne0(H,G,d,draft),lo=drwLo(d);return s&&lo<1?',
  'function drwOne(H,G,d,draft){let s=drwOne0(H,G,d.txt!=null&&!draft?Object.assign({},d,{text:d.txt}):d,draft);const lo=drwLo(d);if(s&&!draft&&(d.lw!=null||d.ls!=null))s=drwStroke(s,d.lw,d.ls);/* MARKET DESK CI1: txt, lw, ls */return s&&lo<1?')

# ---------- the menu closes when the tab changes ----------
R('function render(){\n  if(!S.loaded)return;\n', 'function render(){\n  if(!S.loaded)return;mdMenu.sync();/* MARKET DESK CI1 */\n')

# ---------- the Chart tab's right-click ----------
R('exAttachDrw();new ResizeObserver(()=>{EX.w=EX.box.clientWidth-60;',
  'exAttachDrw();/* MARKET DESK CI1 */EX.box.addEventListener("contextmenu",exCtx);new ResizeObserver(()=>{EX.w=EX.box.clientWidth-60;')

out = s.encode('utf-8'); open(P, 'wb').write(out)
print('CI1 applied:', hashlib.sha256(out).hexdigest())

#!/usr/bin/env python3
"""MARKET DESK SB1: Studies board only (Tarun, 24 Dec).
- Double-click on a sticky, text or shape edits it (it made a new note: the pointer capture sent dblclick to the canvas).
  Arrows, pen strokes and pictures: double-click does nothing. Empty canvas still makes a sticky.
- Copy, cut and paste for every item, within and across boards.
- Group / ungroup (optional item field g), and an Arrange popover (align, distribute, group) for two or more items.
- One selected picture gets a bar under it: Replace image, Crop (optional item field crop:{x,y,w,h}), Preview.
Unchanged: everything outside the Studies board; the stored board format apart from those two optional fields.
Run from the repo root: python3 design/build/sb1_board_edit.py
"""
import hashlib, sys

P = 'app/market-desk.html'
BASE = 'e5736309c36e7d841911bc92db003546868acf97ffe7489f5d123de4441717f7'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK SB1' in s: sys.exit('SB1 already applied')
if hashlib.sha256(raw).hexdigest() != BASE: sys.exit('base SHA mismatch: found ' + hashlib.sha256(raw).hexdigest())


def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('expected %d match(es), found %d for: %s' % (n, c, a[:100]))
    s = s.replace(a, b)


CSS = open(__file__.replace('.py', '.css'), encoding='utf-8').read()
JS = open(__file__.replace('.py', '.js'), encoding='utf-8').read()

# CSS, after the last rule of the board's own block
END = '/* END MARKET DESK M34 */\n'
a = s.index('#studyEl .sfb .drw .pt{')
b = s.index(END, a) + len(END)
R(s[a:b], s[a:b] + CSS)

# the code, inside the board's closure
R('return {mount,leave,paste,_q:Q,', JS + 'return {mount,leave,paste,_q:Q,')

# double-click and caret
a = s.index('  vp.addEventListener("dblclick",e=>{if(!Q.ld)return;const id=hitItem(e.target);')
b = s.index('\n', a)
R(s[a:b], '  vp.addEventListener("dblclick",sbDbl);/* MARKET DESK SB1 */')
R('function edit(id){const el=world', 'function edit(id,pt){const el=world')
R('try{const r=document.createRange();r.selectNodeContents(el);r.collapse(false);const s=getSelection();s.removeAllRanges();s.addRange(r)}catch(e){}\n  el.onblur',
  'try{sbCaret(el,pt)}catch(e){}\n  el.onblur')

# groups: selecting, marquee, duplicate
R('if(e.shiftKey){Q.sel.has(id)?Q.sel.delete(id):Q.sel.add(id)}else if(!Q.sel.has(id))Q.sel=new Set([id]);', 'sbPick(id,e.shiftKey);')
R('b.x+b.w<=z.x&&b.y+b.h<=z.y}).map(i=>i.id))}', 'b.x+b.w<=z.x&&b.y+b.h<=z.y}).map(i=>i.id));sbWhole(Q.sel)}')
R('delete c.from;delete c.to;n.push(c)}B().items.push(...n);', 'delete c.from;delete c.to;n.push(c)}sbRegroup(n);B().items.push(...n);')

# picture storing shared by add and replace
a = s.index('async function addBlob(blob,at){')
b = s.index('  const w=Math.min(640,nw||640),h=Math.round(w*((nh||400)/(nw||640)));push();', a)
old = s[a:b]
head = 'async function addBlob(blob,at){if(!Q.ld)return;if(Q.err){toast("Your boards file couldn\\u2019t be read, so nothing new is saved.");return}'
if not old.startswith(head): sys.exit('addBlob head is not as expected')
body = old[len(head):]
for need in ('let src="",url="";', 'if(!rel)return;', 'idbDo("blobs","readwrite"', 'im.naturalHeight'):
    if body.count(need) != 1: sys.exit('addBlob is not as expected: ' + need)
R(old, 'async function sbStore(blob){' + body.replace('if(!rel)return;', 'if(!rel)return null;') + '  return{src,url,nw,nh}}\n'
  + head + '\n  const st=await sbStore(blob);if(!st)return;const {src,nw,nh}=st;\n')

# picture crop style, bars, keys, leaving, wiring
R('const cap=el.querySelector(".cap");cap.textContent=it.cap||"";cap.hidden=!it.cap}', 'const cap=el.querySelector(".cap");cap.textContent=it.cap||"";cap.hidden=!it.cap;sbCropStyle(it,el)}')
R('function placeCtx(){const its=[...Q.sel].map(byId).filter(Boolean);if(!its.length||',
  'function placeCtx(){sbBar();const its=[...Q.sel].map(byId).filter(Boolean);if(!its.length||Q.crop||')
R('zl.textContent=Math.round(v.z*100)+"%";placeCtx()}', 'zl.textContent=Math.round(v.z*100)+"%";sbCropDraw();placeCtx()}')
a = s.index('if(e.key==="Escape"){if(typing&&R.contains(t)){t.blur();return}')
R(s[a:a + 60], 'if(sbKeys(e))return;\n  ' + s[a:a + 60])
R('function leave(){if(!R)return;flush();', 'function leave(){if(!R)return;sbClose();flush();')
R('wire();setTool("select");load()}', 'wire();sbWire();setTool("select");load()}')

out = s.encode('utf-8'); open(P, 'wb').write(out)
print('SB1 applied:', hashlib.sha256(out).hexdigest())

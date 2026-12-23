#!/usr/bin/env python3
"""MARKET DESK M34 (DECISIONS T-48): the Studies tab is a freeform board and nothing else.
- Tarun (22 Dec): "i told you design the studies tab , like freeform , i dont want all those thing int that tab". On 17 Dec: "studies was
  a freeform based board ... it was like freeform , infact much more better than that".
- His own SFP Board page is the reference: a dotted canvas with sticky notes, text, rectangles, ellipses, arrows that stay attached to the
  cards they join, a pen, pasted or dropped pictures and chart screenshots, zoom and pan, several boards, and a drawer that lays out a
  week's charts and plan as stickies. Rebuilt here inside #studyEl, in the app's theme, with the app's own files.
- Saving: by itself, 0.4 s after a change. In the Mac app: <journal folder>/studies/boards.json, pictures under studies/board/, and the
  file as it was copied to studies/backups/boards-<NY date>.json before the day's first change. A file that can't be read is left as it
  is and the board says so. Without file access: this browser's IndexedDB ("md-studies-board").
- The Plan board, Notes, Week vs plan and Playbook views are no longer shown. Their code stays, and their saved data
  (studies/studies.json, the journal's studynotes and playbook records) is not read, changed or deleted.
- No sample charts and no plan text are built in; the drawer reads only his own journal (week plans and chart packs).
Run from the repo root after M33: python3 design/build/m34_studies_board.py
"""
import hashlib, sys

P = 'app/market-desk.html'
BASE = '673e64dad63b5ed4654112e8f52fd01431b4d7a4f0d3bf78208faaa77a2993b1'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK M34' in s: sys.exit('M34 already applied')
if hashlib.sha256(raw).hexdigest() != BASE: sys.exit('base SHA mismatch: found ' + hashlib.sha256(raw).hexdigest())


def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('expected %d match(es), found %d for: %s' % (n, c, a[:100]))
    s = s.replace(a, b)


CSS = open(__file__.replace('.py', '.css')).read()
JS = open(__file__.replace('.py', '.js')).read()

# ---------- CSS, after the M30 block ----------
R('/* END MARKET DESK M30 */\n', '/* END MARKET DESK M30 */\n' + CSS)

# ---------- Studies shows the board in #studyEl; main is hidden on that tab ----------
R('const stOn=S.view==="study";main.hidden=false;$("studyEl").hidden=true;/* MARKET DESK M24: Studies renders in main */',
  'const stOn=S.view==="study";main.hidden=stOn;$("studyEl").hidden=!stOn;/* MARKET DESK M34: Studies is the freeform board in #studyEl */')
R('main.innerHTML=(S.view==="insights"?insightsHtml():S.view==="review"?reviewHtml():stOn?stHtml():',
  'main.innerHTML=(S.view==="insights"?insightsHtml():S.view==="review"?reviewHtml():stOn?"":')
R('if(S.view==="cal"){ecLoad(false);elMount()}if(S.view==="exec")exMount();',
  'if(S.view==="cal"){ecLoad(false);elMount()}if(S.view==="exec")exMount();if(stOn)SB.mount();else SB.leave();/* MARKET DESK M34 */')

# ---------- a picture pasted on Studies goes onto the board ----------
R('async function takeImage(blob){if(S.view==="study"){await stImage(blob);return}/* MARKET DESK M24 */',
  'async function takeImage(blob){if(S.view==="study"){await SB.paste(blob);return}/* MARKET DESK M34 (M24 stImage kept, unused) */')

# ---------- the board itself, before the top bar code ----------
R('\n/* ---------- MARKET DESK M3: top bar (replaces the sidebar navigation) ---------- */',
  '\n' + JS + '\n/* ---------- MARKET DESK M3: top bar (replaces the sidebar navigation) ---------- */')

out = s.encode('utf-8'); open(P, 'wb').write(out)
print('M34 applied:', hashlib.sha256(out).hexdigest())

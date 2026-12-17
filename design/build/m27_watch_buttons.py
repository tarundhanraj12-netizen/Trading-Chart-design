#!/usr/bin/env python3
"""MARKET DESK M27 (DECISIONS T-35): the Watch popover shows which choice is picked.
- Tarun (17 Dec, arming his first live watch): "i am not able to tap into anything, like bullish, bearish, they are just like dry
  buttons, nothing is working in them". The clicks did work (M17 tests pass), but the app has no general .btn.on style, so the picked
  Direction, Confirm on, News and Expires buttons looked the same as the others, and a disabled "Watch this zone" looked enabled.
- Now, inside the popover only: the picked button is filled with the theme's blue (--acc, text --onacc), the main action ("Watch this
  zone" / "Save", which carry .on) is filled the same way, a disabled button is faded with a not-allowed cursor, and every button shows
  a pointer cursor and a hover tint. Tokens only.
- A choice is also taken on the press (pointerdown), not only on the click, so it holds even if the bar is redrawn between the press
  and the release (a lost click looks exactly like a dead button). Setting a choice twice is harmless.
Run from the repo root after M25: python3 design/build/m27_watch_buttons.py
"""
import hashlib, sys

P = 'app/market-desk.html'
BASE = '3e65a90d5b54b9259c2b8af873605de7232778e55eecb3809ede0a9774a1c124'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK M27' in s: sys.exit('M27 already applied')
if hashlib.sha256(raw).hexdigest() != BASE: sys.exit('base SHA mismatch: found ' + hashlib.sha256(raw).hexdigest())

END17 = '/* END MARKET DESK M17 */\n'
if s.count(END17) != 1: sys.exit('expected one M17 CSS end marker')
CSS = (END17 +
       '/* MARKET DESK M27 (T-35): the Watch popover shows the picked choice (filled blue), the main action, and a disabled button */\n'
       '.drwbar .wzp .btn{cursor:pointer}\n'
       '.drwbar .wzp .btn:hover:not(:disabled){background:var(--soft)}\n'
       '.drwbar .wzp .btn.on{background:var(--acc);border-color:var(--acc);color:var(--onacc);font-weight:600}\n'
       '.drwbar .wzp .btn.on:hover:not(:disabled){background:var(--acc)}\n'
       '.drwbar .wzp .btn:disabled{opacity:.45;cursor:not-allowed}\n'
       '/* END MARKET DESK M27 */\n')
s = s.replace(END17, CSS)


def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('expected %d match(es), found %d for: %s' % (n, c, a[:90]))
    s = s.replace(a, b)


R('''  if(e.type!=="click"||!b)return false;if(b.hasAttribute("data-dbo")){H.wzOpen=false;return false}''',
  '''  if(e.type==="pointerdown"){if(b&&b.dataset.wzo&&H.wzOpen){wzDraft(H,o,wzFor(o.id))[b.dataset.wzo]=b.dataset.v;drwBar(H);return true}return false}/* MARKET DESK M27 */
  if(e.type!=="click"||!b)return false;if(b.hasAttribute("data-dbo")){H.wzOpen=false;return false}''')
R('''H.bar.addEventListener("pointerdown",e=>e.stopPropagation());''',
  '''H.bar.addEventListener("pointerdown",e=>{e.stopPropagation();if(!e.button)drwBarEvt(H,e)});/* MARKET DESK M27 */''')

out = s.encode('utf-8')
open(P, 'wb').write(out)
print('M27 applied:', hashlib.sha256(out).hexdigest())

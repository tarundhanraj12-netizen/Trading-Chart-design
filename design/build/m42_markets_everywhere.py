#!/usr/bin/env python3
"""MARKET DESK M42 (DECISIONS T-56): every market can be added from every tab.
- Tarun (23 Dec): "why dont we have all these markets on other tabs too ?"
- One Add markets panel (search, every market in the Markets card's type groups, icons, no company names), opened by a + on the Week tab's
  and the Calendar's Markets columns and by "+ Add markets" on the Journal. A perp added there joins his list (sfpPerps), so it shows on
  every tab, the Chart tab's Markets card included.
- The Journal's market tiles and the Insights market filter are grouped by type when more than one type is there.
- The Chart tab (its Markets card already has this) and the Studies board's layout are unchanged. Run after M41 (the Brent row).
"""
import hashlib, sys

P = 'app/market-desk.html'
BASE = 'be8422603175d3b0a46c8fdd4d6cbaa226e5031da8270ab7c75c163cf3bab354'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK M42' in s: sys.exit('M42 already applied')
if hashlib.sha256(raw).hexdigest() != BASE: sys.exit('base SHA mismatch: found ' + hashlib.sha256(raw).hexdigest())


def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('expected %d match(es), found %d for: %s' % (n, c, a[:100]))
    s = s.replace(a, b)


here = __file__[:-3]
CSS, JS = open(here + '.css').read(), open(here + '.js').read()

# styles and code, after the M38 Markets card's
R('/* END MARKET DESK M38 */\n/* MARKET DESK M31 (T-45)', '/* END MARKET DESK M38 */\n' + CSS + '/* MARKET DESK M31 (T-45)')
i = s.index('/* END MARKET DESK M38 */', s.index('function wlCard('))
j = i + len('/* END MARKET DESK M38 */\n')
s = s[:j] + JS + '/* END MARKET DESK M42 */\n' + s[j:]

# Week tab: + on the Markets column
R('extra:wtColx("lc"),body:rows+leg})', 'extra:mpBtn("wt-mpb")+wtColx("lc"),body:rows+leg})/* MARKET DESK M42 */')
# Calendar: + on the Markets column
R('extra:elColx("lc",L.narrow),body:h})}', 'extra:mpBtn("el-mpb")+elColx("lc",L.narrow),body:h})}/* MARKET DESK M42 */')
# Journal: tiles in type groups; "+ Add markets" opens the panel, his own symbol is still added as before
R("assetsAll().map(a=>{const p=P[a],mine=ex.filter", "mkGrouped(assetsAll(),a=>{const p=P[a],mine=ex.filter")
R("'</span></span></button>'}).join(\"\")+\n    (S.assetEdit===\"new\"?", "'</span></span></button>'})+\n    (S.assetEdit===\"new\"?")
R('<button type="button" class="addtile" data-act="newasset">+ Add asset</button>',
  '<button type="button" class="addtile" data-mpopen="1" aria-haspopup="dialog" aria-expanded="false">+ Add markets</button><button type="button" class="addtile" data-act="newasset">+ Your own symbol</button>')
# Insights: the market filter in type groups
R("assetsAll().map(a=>'<option value=\"'+esc(a)+'\"'+(S.fasset===a?\" selected\":\"\")+'>'+esc(mkName(a))+'</option>').join(\"\")",
  "mkOpts(assetsAll(),S.fasset)")

out = s.encode('utf-8'); open(P, 'wb').write(out)
print('M42 applied:', hashlib.sha256(out).hexdigest())

"""U5 colour audit for the Market Desk dark chart (rev 3, 15 Dec 2026).

One rule set, applied the same way to "today on dark" and "proposed on dark":
  line  : contrast >= 3:1 against the chart background (WCAG 1.4.11 non-text)
  text  : contrast >= 4.5:1 (WCAG 1.4.3, 11-12 px labels)
  fill  : contrast on dark >= the same fill's contrast on today's white chart
          (visibility preserved; fills are areas behind candles, not judged by 3:1)
  decorative : an element deliberately kept faint. It is NOT a pass: it is reported
          as "below threshold, decorative by decision", with its contrast shown.
Colours are blended with their own transparency onto the background before measuring.
"""
import json
BG = '#090E14'; WHITE = '#FFFFFF'

def rgb(h):
    h = h.lstrip('#'); h = ''.join(c * 2 for c in h) if len(h) == 3 else h
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def blend(fg, a, bg):
    f, b = rgb(fg), rgb(bg); return '#%02X%02X%02X' % tuple(round(f[i] * a + b[i] * (1 - a)) for i in range(3))
def lum(h):
    c = [x / 255 for x in rgb(h)]; c = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in c]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]
def cr(a, b):
    x, y = sorted([lum(a), lum(b)], reverse=True); return (x + .05) / (y + .05)
def min_alpha(fg, target, bg=BG):
    for k in range(1, 101):
        if cr(blend(fg, k / 100, bg), bg) >= target - 1e-9: return k / 100
    return None

# (id, group, item, kind, colour, alpha today, proposal colour, proposal alpha, note)
ITEMS = [
 ('I1','ICT','Midnight lines (dashed 1 3)','line','#787b86',1,None,None,''),
 ('I2','ICT','Day-of-week labels (12 px)','text','#787b86',1,None,None,''),
 ('I3','ICT','Opening-price lines (dotted 1 3)','line','#787b86',1,None,None,''),
 ('I4','ICT','Opening-price labels (12 px)','text','#787b86',1,None,None,''),
 ('I5','ICT','SD lines','line','#787b86',1,None,None,''),
 ('I6','ICT','Session highlight fill','fill','#787b86',.10,'#787b86',.12,''),
 ('I7','ICT','Opening-time verticals (London open, 08:30, Europe open)','line','#008080',.40,'#008080',.81,'option A: meets 3:1'),
 ('I8','ICT','CBDR/ASIA/FLOUT box fill','fill','#787b86',.10,'#787b86',.12,''),
 ('I9','ICT','CBDR/ASIA/FLOUT box outline','line','#787b86',.10,'#787b86',.12,'option B: decorative (outline equals fill today)'),
 ('I10','ICT','Box watermark label (CBDR/ASIA/FLOUT, large faint text)','text','#808080',.20,'#808080',.20,'decorative watermark'),
 ('I11','ICT','Range table: in range (text)','text','#1cac78',1,None,None,''),
 ('I12','ICT','Range table: out of range (text)','text','#ff4040',1,None,None,''),
 ('Z1','Zones','Long 62-79% zone fill','fill','#089981',.10,'#089981',.12,''),
 ('Z2','Zones','Short 62-79% zone fill','fill','#f23645',.10,'#f23645',.17,''),
 ('Z3','Zones','Zone labels long (11 px)','text','#089981',1,None,None,''),
 ('Z4','Zones','Zone labels short (11 px)','text','#f23645',1,None,None,''),
 ('Z5','Zones','Level lines blue (Asia +/- pips)','line','#2962ff',.9,None,None,''),
 ('Z6','Zones','Level labels blue (11 px)','text','#2962ff',1,'#5B8CFF',1,''),
 ('Z7','Zones','Level lines orange','line','#ff9800',.9,None,None,''),
 ('Z8','Zones','Time band fill (protraction, buy/sell window)','fill','#2962ff',.05,'#2962ff',.09,''),
 ('Z9','Zones','Time band labels (11 px)','text','#2962ff',1,'#5B8CFF',1,''),
 ('Z10','Zones','Picked zone band','fill','#2962ff',.10,'#2962ff',.17,''),
 ('P1','Positions','Target fill','fill','#089981',.20,None,None,''),
 ('P2','Positions','Stop fill','fill','#f23645',.20,'#f23645',.27,''),
 ('P3','Positions','Entry line','line','#787b86',1,None,None,''),
 ('D1','Drawings','Palette blue','line','#2962ff',1,None,None,''),
 ('D2','Drawings','Palette red','line','#f23645',1,None,None,''),
 ('D3','Drawings','Palette green','line','#089981',1,None,None,''),
 ('D4','Drawings','Palette orange','line','#ff9800',1,None,None,''),
 ('D5','Drawings','Palette purple','line','#9c27b0',1,None,None,''),
 ('D6','Drawings','Palette cyan','line','#00bcd4',1,None,None,''),
 ('D7','Drawings','Palette grey (trend default)','line','#787b86',1,None,None,''),
 ('D8','Drawings','Palette near-black (U4)','line','#131722',1,'#D1D4DC',1,'U4 paint-time ink'),
 ('C1','Candles','Up','line','#089981',1,None,None,''),
 ('C2','Candles','Down','line','#f23645',1,None,None,''),
]
NEED = {'line': 3.0, 'text': 4.5}
DECORATIVE = {'I9', 'I10'}  # proposed classification, pending Tarun's decision

def judge(kind, c, white_ref, decorative):
    need = white_ref if kind == 'fill' else NEED[kind]
    if c >= need - 1e-9: return 'PASS', need
    return ('DECORATIVE (below threshold)' if decorative else 'FAIL'), need

rows = []
for iid, g, name, kind, col, a, pc, pa, note in ITEMS:
    white = cr(blend(col, a, WHITE), WHITE)
    now = cr(blend(col, a, BG), BG)
    st_now, need = judge(kind, now, white, False)
    changed = pc is not None
    if not changed: pc, pa = col, a
    prop = cr(blend(pc, pa, BG), BG)
    st_prop, _ = judge(kind, prop, white, iid in DECORATIVE)
    rows.append(dict(id=iid, group=g, item=name, kind=kind, colour=col, alpha=a, white_contrast=round(white, 2),
                     dark_now=round(now, 2), status_now=st_now, threshold=round(need, 2),
                     proposed_colour=pc if changed else None, proposed_alpha=pa if changed else None,
                     dark_proposed=round(prop, 2), status_proposed=st_prop, note=note))

alts = {
 'I7_same_teal_008080_min_alpha_for_3to1': min_alpha('#008080', 3.0),
 'I7_008080_contrast_at_full_opacity': round(cr('#008080', BG), 2),
 'I9_same_grey_787b86_min_alpha_for_3to1': min_alpha('#787b86', 3.0),
 'I10_same_grey_808080_min_alpha_for_4.5to1': min_alpha('#808080', 4.5),
}
if __name__ == '__main__':
    for r in rows:
        print(f"{r['id']:4s} {r['kind']:5s} {r['item'][:46]:46s} now {r['dark_now']:5.2f} {r['status_now']:5s} | "
              f"proposed {r['dark_proposed']:5.2f} need {r['threshold']:4.2f} {r['status_proposed']}")
    print(json.dumps(alts, indent=1))
    json.dump({'rules': __doc__, 'background': BG, 'items': rows, 'alternatives': alts},
              open(__file__.replace('.py', '.json'), 'w'), indent=1)

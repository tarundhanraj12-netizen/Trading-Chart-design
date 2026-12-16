"""M15 (F0 §5 row M15, F8): chart styling, styles only. The chart legend at the spec's type (§2 table "Chart legend": 12.5 / 500 at 1440),
figures in tabular numerals so the legend does not jump in width as prices tick, the symbol line in the primary ink.
Applies to app/market-desk.html only. Base: the M14 build (77d9f0f0...). Asserts the base SHA, refuses to run twice, exact-count replacements.
Kept as they are, on purpose (§2 row M15 says styles only, placement 0.00 px): the last-price pill (LWC 4.1.3's own price-scale label, already
in the up / down colours), the level and zone labels (canvas renderers; their placement is unchanged), every chart option and the opacity matrix.
CSS: one new <style> block "MARKET DESK M15", every rule rooted at .exw2 .exlg; tokens only.
"""
import sys,hashlib
P='app/market-desk.html'
BASE='77d9f0f090ba41309749cf8e01d1651d3d2690e3d4792a0fd2c1a6b83f086990'
raw=open(P,'rb').read(); s=raw.decode('utf-8')
if 'MARKET DESK M15' in s: sys.exit('M15 already applied')
if hashlib.sha256(raw).hexdigest()!=BASE: sys.exit('base SHA mismatch: found '+hashlib.sha256(raw).hexdigest())
A='/* END MARKET DESK M14 */\n</style>\n'
if s.count(A)!=1: sys.exit('anchor count')
CSS='''<style>
/* MARKET DESK M15: chart legend type (spec §2: 12.5 / 500), tabular figures; rooted at .exw2 .exlg */
.exw2 .exlg{font-size:12.5px;font-weight:500;gap:12px;font-variant-numeric:tabular-nums}
.exw2 .exlg b{font-weight:600;color:var(--ink)}
.exw2 .exlg i{margin-left:4px}
/* END MARKET DESK M15 */
</style>
'''
s=s.replace(A,A+CSS)
open(P,'wb').write(s.encode('utf-8'))
print('M15 applied:',hashlib.sha256(s.encode('utf-8')).hexdigest())

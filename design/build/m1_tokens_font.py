"""M1 (F1a): Market Desk dark tokens + embedded Inter. Applies to app/market-desk.html only.
- Forces the dark colour scheme (decision D2). The light values stay in each light-dark() pair, so this is reversible.
- Dark side of the 22 existing CSS variables set to the measured Market Desk tokens; new tokens added.
- Google Fonts (Geist) removed; Inter (OFL, subset WOFF2) embedded as data: URIs; numbers use tabular figures.
- No change to layout, logic, chart engine, drawings, data or font SIZES (component sizes come in later phases).
Run: python3 design/build/m1_tokens_font.py   (refuses to run twice)"""
import base64,re,sys,hashlib
P='app/market-desk.html'; s=open(P).read()
if 'MARKET DESK M1' in s: sys.exit('M1 already applied')
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: sys.exit(f'expected {n} x {a[:70]!r}, found {c}')
    s=s.replace(a,b)
# 1 fonts: drop Google Fonts, embed Inter
R('<link rel="preconnect" href="https://fonts.googleapis.com">\n','')
R('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700&family=Geist+Mono:wght@400;500;600&display=swap">\n','')
ff=''.join(f"@font-face{{font-family:Inter;font-style:normal;font-weight:{w};font-display:swap;src:url(data:font/woff2;base64,{base64.b64encode(open(f'app/fonts/Inter-{n}.woff2','rb').read()).decode()}) format('woff2')}}\n"
           for n,w in [('Regular',400),('Medium',500),('SemiBold',600),('Bold',700)])
i=s.index(':root{color-scheme:light dark;')
s=s[:i]+'/* MARKET DESK M1: Inter (c) The Inter Project Authors, SIL Open Font License 1.1 (app/fonts/OFL-Inter.txt), subset WOFF2 */\n'+ff+s[i:]
# 2 force dark (D2); light values kept for reversibility
R(':root{color-scheme:light dark;',':root{color-scheme:dark; /* MARKET DESK M1: dark always (D2); light values kept in each pair */')
R(':root[data-theme=light]{color-scheme:light}',':root[data-theme=light]{color-scheme:dark}')
# 3 dark values = measured Market Desk tokens (docs/MARKET_DESK_DESIGN_SPEC.md section 2)
DARK={'--bg':'#05090E','--side':'#0D121A','--card':'#0D121A','--soft':'#11171F','--tint':'#0B1017','--line':'#1A212C','--line2':'#232C39',
      '--ink':'#F2F5F9','--ink2':'#BBC4CE','--mut':'#8B95A5','--faint':'#7E8898','--acc':'#229AFA','--accs':'#0A2F52',
      '--pro':'#27C490','--pros':'#0E2A24','--los':'#FF5C66','--loss':'#2E1419','--star':'#F0A93B'}
for k,v in DARK.items():
    pat=re.compile(re.escape(k)+r':light-dark\((#[0-9A-Fa-f]{6}),(#[0-9A-Fa-f]{6})\)')
    m=pat.findall(s)
    if len(m)!=1: sys.exit(f'{k}: expected one light-dark pair, found {len(m)}')
    s=pat.sub(lambda mm:f'{k}:light-dark({mm.group(1)},{v})',s)
new=('--page:#05090E;--bar:#090E14;--accf:#0A5EAF;--sel:#11263C;--up:#12C99B;--dn:#F23645;--chk:#10D877;--warn:#F0A93B;'
     '--plot:#090E14;--grid:#121821;--ink-chart:#D1D4DC;')
R('--sh:0 1px 2px light-dark(rgba(16,24,40,.05),rgba(0,0,0,.3))}','--sh:0 1px 2px light-dark(rgba(16,24,40,.05),rgba(0,0,0,.3));\n/* MARKET DESK M1 new tokens */'+new+'}')
# 4 font families
R('font:15px/1.5 Geist,Inter,system-ui,sans-serif;','font:15px/1.5 Inter,system-ui,-apple-system,sans-serif;')
R('.mono{font-family:"Geist Mono",ui-monospace,Menlo,monospace;','.mono{font-family:Inter,system-ui,sans-serif;')
R("font-family:'Geist Mono',monospace;","font-family:Inter,system-ui,sans-serif;font-variant-numeric:tabular-nums;",2)
R('font:12px "Geist Mono",ui-monospace,monospace}','font:12px Inter,system-ui,sans-serif}')
R('Geist + Geist Mono.','Inter (embedded; was Geist). MARKET DESK: dark terminal theme.')
assert 'Geist' not in s.replace('was Geist','')
open(P,'w').write(s)
print('M1 applied', hashlib.sha256(s.encode()).hexdigest())

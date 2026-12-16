"""M2 check U5: design/audit/contrast.py adapted to read the CANDIDATE. For every audited item the colour and alpha are extracted from the
candidate's source (not copied from the audit), compared with the approved proposal, and judged with the audit's own rules.
Pass = 0 FAIL, and I9/I10 are reported as decorative (decisions D, E). usage: u5_audit.py <candidate.html>"""
import importlib.util,re,sys,json
REPO="<repo>"
sp=importlib.util.spec_from_file_location("contrast",REPO+"/design/audit/contrast.py");C=importlib.util.module_from_spec(sp);sp.loader.exec_module(C)
src=open(sys.argv[1]).read()
def one(rx,n=1,g=1):
    m=re.findall(rx,src)
    if len(m)<n:raise SystemExit(f"not found in candidate: {rx}")
    return m[0] if isinstance(m[0],str) else m[0]
def rgba(s):
    m=re.match(r'rgba\((\d+),(\d+),(\d+),([.\d]+)\)',s);return '#%02X%02X%02X'%tuple(map(int,m.groups()[:3])),float(m.group(4))
GR=one(r'GR="(#[0-9a-fA-F]{6})"');BL=one(r'BL="(#[0-9a-fA-F]{6})"');BT=one(r'BT="(#[0-9a-fA-F]{6})"');OR=one(r'OR="(#[0-9a-fA-F]{6})"')
colL,colS=re.search(r'col=L\?"(#[0-9a-fA-F]{6})":"(#[0-9a-fA-F]{6})"',src).groups()
zone=re.search(r'zone\(a,z,t0,lab\+" 62–79%",col,L\?\.(\d+):\.(\d+)\)',src);zl,zs=float('.'+zone.group(1)),float('.'+zone.group(2))
box=re.search(r'fill="(rgba\(120,123,134,[.\d]+\))" stroke="(rgba\(120,123,134,[.\d]+\))"',src)
sess=re.search(r'Math\.max\(0,cl\(xz\)-cl\(xa\)\)\+\'" height="\'\+H\+\'" fill="(rgba\(120,123,134,[.\d]+\))"',src)
vert=set(re.findall(r'"(rgba\(0,128,128,[.\d]+\))"',src));assert len(vert)==1
wm=re.search(r'text-anchor="middle" fill="(rgba\(128,128,128,[.\d]+\))"',src).group(1)
tband=re.search(r'fill="\'\+BL\+\'" fill-opacity="\.(\d+)"',src);picked=re.search(r'fill="(#[0-9a-fA-F]{6})" fill-opacity="\.(\d+)"/>\'}',src)
pfa=float(re.search(r'pfa=pf===\.2\?"(\.\d+)"',src).group(1));pfs=float(re.search(r'pfs=pf===\.2\?"(\.\d+)"',src).group(1))
tgt=re.search(r'fill="(#[0-9a-fA-F]{6})" fill-opacity="\'\+pfa\+\'"',src).group(1)
pal=re.search(r'const DT_PAL=\[([^\]]*)\]',src).group(1).replace('"','').split(',')
candle=re.search(r'upColor:"(#[0-9a-fA-F]{6})",downColor:"(#[0-9a-fA-F]{6})"',src).groups()
inkc=re.search(r'--ink-chart:(#[0-9A-Fa-f]{6})',src).group(1);has_u4='function u4(c)' in src and 'c=u4(d.color' in src
ent=re.search(r'stroke="\'\+\(sel\?H\.ink:"(#[0-9a-fA-F]{6})"\)',src).group(1)
tbl=re.search(r'\?"(#[0-9a-fA-F]{6})":"(#[0-9a-fA-F]{6})";\n?\s*C\.tbl|v<=z\)\?"(#[0-9a-fA-F]{6})":"(#[0-9a-fA-F]{6})"',src)
tin,tout=[x for x in tbl.groups() if x]
E={ # id -> (colour, alpha) read from the candidate
 'I1':(GR,1),'I2':(GR,1),'I3':(GR,1),'I4':(GR,1),'I5':(GR,1),'I6':rgba(sess.group(1)),'I7':rgba(vert.pop()),'I8':rgba(box.group(1)),'I9':rgba(box.group(2)),'I10':rgba(wm),
 'I11':(tin,1),'I12':(tout,1),'Z1':(colL,zl),'Z2':(colS,zs),'Z3':(colL,1),'Z4':(colS,1),'Z5':(BL,.9),'Z6':(BT,1),'Z7':(OR,.9),'Z8':(BL,float('.'+tband.group(1))),'Z9':(BT,1),
 'Z10':(picked.group(1),float('.'+picked.group(2))),'P1':(tgt,float(pfa)),'P2':('#f23645',float(pfs)),'P3':(ent,1),
 'D1':(pal[0],1),'D2':(pal[1],1),'D3':(pal[2],1),'D4':(pal[3],1),'D5':(pal[4],1),'D6':(pal[5],1),'D7':(pal[6],1),'D8':(inkc if has_u4 else pal[7],1),'C1':(candle[0],1),'C2':(candle[1],1)}
bad=0;out=[]
for iid,g,name,kind,col,a,pc,pa,note in C.ITEMS:
    want=(pc,pa) if pc is not None else (col,a)
    got=E[iid];c0=got[0].upper();w0=want[0].upper();ok=(c0==w0 and abs(got[1]-want[1])<1e-9)
    white=C.cr(C.blend(col,a,C.WHITE),C.WHITE);now=C.cr(C.blend(got[0],got[1],C.BG),C.BG)
    st,need=C.judge(kind,now,white,iid in C.DECORATIVE)
    if not ok or st=='FAIL':bad+=1
    out.append((iid,name[:44],kind,got,'matches approved' if ok else f'DIFFERS from approved {want}',round(now,2),round(need,2),st))
for r in out:print(*r,sep=' | ')
fails=[r for r in out if r[-1]=='FAIL'];dif=[r for r in out if r[4]!='matches approved']
print(f"items {len(out)}  PASS {sum(r[-1]=='PASS' for r in out)}  DECORATIVE {sum(r[-1].startswith('DECOR') for r in out)}  FAIL {len(fails)}  differs-from-approved {len(dif)}")
sys.exit(1 if bad else 0)

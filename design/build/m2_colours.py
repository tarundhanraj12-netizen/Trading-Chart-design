"""M2 (F1b): colour integration for Market Desk. Applies to app/market-desk.html only (refuses to run twice).
Applied to the M3+M4 build 3ad3a78f.  COLOURS ONLY: no geometry, no logic, no LWC upgrade, no stored-data change.
1. CSS chrome literals -> tokens (tab by tab). Every new token is light-dark(<original light literal>, <spec dark token>),
   so the light values stay for reversibility. Tints use color-mix() of the same token. Neutral black elevation shadows and
   scrims are kept (they are not surfaces). Brand logo gradients and the app-icon canvas are kept.
   White text on a filled accent/green control is no longer white: --onacc / --onup (text on --accf / --up fills) so that text
   stays >= 4.5:1; the fill of .btn.pri, .msg.u, .rvg.on, .wkr.pick, hint pills, .rptag is --accf (spec accent.fill) not --acc.
2. Lightweight Charts (Chart, Chart desk, Charts): layout.background = --plot, textColor = --ink-chart, grid = --grid, scale
   borders = --line. Read through MC() because light-dark() tokens do not resolve in getPropertyValue.
3. U4 (paint time only): a stored drawing colour below 3:1 against --plot is painted --ink-chart (#D1D4DC). Stored colour,
   geometry, opacity and the data-dbc value are never changed. The #131722 swatch is shown light and labelled
   "Ink (shown light on dark charts)".
4. U5 (approved A-G): ICT opening-time verticals alpha .40 -> .81; session/box fill and box outline .10 -> .12 (outline stays
   decorative, watermark unchanged); Zones: long fill .12, short fill .17, time band .09, picked band .17, blue labels #5B8CFF
   (lines unchanged); position stop fill .20 -> .27 (default strength only).
4b. Legibility of stored drawing colours (paint time only, same rule family as U4): label text (price/time tags, rect and text-drawing
   labels, fib level text) below 4.5:1 on --plot is painted in the same hue mixed toward --ink-chart until it reaches 4.5:1; the
   channel's 70 % middle line likewise reaches 3:1. Stored colours are never changed.
4c. Dimmed rows (past days/rows, inactive impact chips) used opacity .45-.6 (text 2.2-3.5:1). Now opacity 1, text --mut, subtle --tint fill, so they stay visibly dimmer than active rows.
    .dk-stage gets the --plot surface so overlays sit on the same colour as the Lightweight Charts canvas.
5. Tag text on filled tags (drwTag/dkTag): white or #05090E, whichever is >= 4.5:1 on that fill.
6. Chart desk P/D overlay: text and line colours moved to the chart palette so they are legible on the dark plot.
7. Carry-forward: .wkev.p1 -> var(--accs); --faint -> --mut only in .tile.done "-", out-of-month days in the highlighted week,
   and out-of-month days on result days.
Not changed: ICT/Zones geometry and logic, drawing geometry, candle colours (M15), drawing palette values, fib level colours,
event-type colours, ICT range-table colours (audited as is), brand gradients.
Run: python3 design/build/m2_colours.py   (refuses to run twice)"""
import sys,hashlib
P='app/market-desk.html'; s=open(P).read()
if 'MARKET DESK M2' in s: sys.exit('M2 already applied')
if 'MARKET DESK M3' not in s: sys.exit('M3+M4 must be applied first')
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: sys.exit(f'expected {n} x {a[:90]!r}, found {c}')
    s=s.replace(a,b)
def mix(tok,p): return f'color-mix(in srgb,var({tok}) {p}%,transparent)'

# ---------- 0. new tokens (light value kept in each pair)
R('--ink-chart:#D1D4DC;}','--ink-chart:#D1D4DC;\n/* MARKET DESK M2 tokens: light-dark(<old light literal>,<spec dark token>) */'
  '--onacc:light-dark(#fff,#F2F5F9);--onup:light-dark(#fff,#05090E);--knob:light-dark(#fff,var(--ink));'
  '--teal:light-dark(#26a69a,var(--up));--tealt:light-dark(#1b7f75,var(--pro));'
  '--red:light-dark(#e0301e,var(--dn));--redt:light-dark(#c62828,var(--los));'
  '--amb:light-dark(#b36200,var(--warn));--ambd:light-dark(#f08a24,var(--warn));}')

# ---------- 1. CSS literals -> tokens
R('background:#fff;color:#000}img{max-width:100%}','background:var(--page);color:var(--ink)}img{max-width:100%}')
R('.ec-now td b{position:absolute;left:6px;top:-9px;background:var(--acc);color:#fff;','.ec-now td b{position:absolute;left:6px;top:-9px;background:var(--accf);color:var(--onacc);')
R('border:1px solid rgba(128,128,140,.35);background:var(--card);color:var(--mut)','border:1px solid var(--line2);background:var(--card);color:var(--mut)')
R('border-radius:999px;background:rgba(128,128,140,.35);position:relative','border-radius:999px;background:var(--line2);position:relative',2)
R('border-radius:50%;background:#fff;transition:left .15s}','border-radius:50%;background:var(--knob);transition:left .15s}',3)
R('.on i{background:#26a69a}','.on i{background:var(--teal)}',2)
R('.ck.on{border-color:#26a69a;background:rgba(38,166,154,.07)}.ck.on i{background:#26a69a;border-color:#26a69a;color:#fff}',
  '.ck.on{border-color:var(--teal);background:'+mix('--teal',7)+'}.ck.on i{background:var(--teal);border-color:var(--teal);color:var(--onup)}')
R('.bact li.now{border-color:#26a69a;background:rgba(38,166,154,.08)}','.bact li.now{border-color:var(--teal);background:'+mix('--teal',8)+'}')
R('.bact .tag.now{background:#26a69a;color:#fff}','.bact .tag.now{background:var(--teal);color:var(--onup)}')
R('.bact .dot.hi{background:#e0301e}.bact .dot.md{background:#f08a24}','.bact .dot.hi{background:var(--red)}.bact .dot.md{background:var(--ambd)}')
R('.bact .tag.as{background:rgba(124,92,255,.12);color:var(--ink)}','.bact .tag.as{background:'+mix('--acc',12)+';color:var(--ink)}')
R('.lcal .dot.hi{background:#e0301e}.lcal .dot.md{background:#f08a24}','.lcal .dot.hi{background:var(--red)}.lcal .dot.md{background:var(--ambd)}')
R('.exa .dot.ny{background:#e0301e}.exa .dot.ld{background:#26a69a}','.exa .dot.ny{background:var(--red)}.exa .dot.ld{background:var(--teal)}')
R('.exs.ld{border-color:#26a69a;background:rgba(38,166,154,.08)}.exs.ny{border-color:#e0301e;background:rgba(224,48,30,.06)}',
  '.exs.ld{border-color:var(--teal);background:'+mix('--teal',8)+'}.exs.ny{border-color:var(--red);background:'+mix('--red',6)+'}')
R('font-size:12.5px;color:#808080;display:flex','font-size:12.5px;color:var(--mut);display:flex')
R('box-shadow:inset 0 0 0 1.5px #2962ff}','box-shadow:inset 0 0 0 1.5px var(--acc)}')
R('.exwl div.in i{color:#2962ff;','.exwl div.in i{color:var(--acc);')
R('.exhint{position:absolute;left:50%;top:8px;transform:translateX(-50%);z-index:6;background:#2962ff;color:#fff;','.exhint{position:absolute;left:50%;top:8px;transform:translateX(-50%);z-index:6;background:var(--accf);color:var(--onacc);')
R('border-left:3px solid #2962ff;','border-left:3px solid var(--acc);')
R('.exc.ny b{color:#c62828}.exc.ld b{color:#1b7f75}','.exc.ny b{color:var(--redt)}.exc.ld b{color:var(--tealt)}')
R('.excp li.h{color:#c62828}.excp li.w{color:#b36200}.excp li.c{color:#1b7f75}','.excp li.h{color:var(--redt)}.excp li.w{color:var(--amb)}.excp li.c{color:var(--tealt)}')
R('font-weight:700;background:#2962ff;color:#fff;border-radius:999px;padding:1px 7px}','font-weight:700;background:var(--accf);color:var(--onacc);border-radius:999px;padding:1px 7px}')
R('.ba2 .bc .ld{color:#1b7f75;font-weight:700}.ba2 .bc .ny{color:#c62828;font-weight:700}','.ba2 .bc .ld{color:var(--tealt);font-weight:700}.ba2 .bc .ny{color:var(--redt);font-weight:700}')
R('.ba2 .bc .why{color:#c62828}.ba2 .bc .wn{color:#b36200}','.ba2 .bc .why{color:var(--redt)}.ba2 .bc .wn{color:var(--amb)}')
R('.ba2 .dot.hi{background:#f23645}.ba2 .dot.md{background:#ff9800}','.ba2 .dot.hi{background:var(--dn)}.ba2 .dot.md{background:var(--warn)}')
R('.exr i.h{color:#e0301e}.exr i.w{color:#f59e0b}.exr i.c{color:#26a69a}','.exr i.h{color:var(--redt)}.exr i.w{color:var(--amb)}.exr i.c{color:var(--teal)}')
R('.exv.ny{color:#e0301e}.exv.ld{color:#26a69a}','.exv.ny{color:var(--redt)}.exv.ld{color:var(--teal)}')
R('.filt .tag.ok{background:#26a69a;color:#fff}.filt .tag.lg{background:rgba(38,166,154,.15);color:#1b7f75}.filt .tag.sh{background:rgba(224,48,30,.12);color:#c62828}.filt .tag.warn{background:rgba(240,138,36,.15);color:#b36200}',
  '.filt .tag.ok{background:var(--teal);color:var(--onup)}.filt .tag.lg{background:'+mix('--teal',15)+';color:var(--tealt)}.filt .tag.sh{background:'+mix('--red',12)+';color:var(--redt)}.filt .tag.warn{background:'+mix('--ambd',15)+';color:var(--amb)}')
R('.qm.y{color:#26a69a}.qm.n{color:#e0301e}','.qm.y{color:var(--teal)}.qm.n{color:var(--redt)}')
R('.btn.pri{background:var(--acc);border-color:var(--acc);color:#fff}','.btn.pri{background:var(--accf);border-color:var(--acc);color:var(--onacc)}')
R('background:rgba(15,18,34,.7);color:#fff;font-size:14px','background:rgba(15,18,34,.7);color:var(--ink);font-size:14px')
R('aspect-ratio:14/10;background:#fff}','aspect-ratio:14/10;background:var(--soft)}')
R('.exlive.on{color:#089981;background:rgba(8,153,129,.10)}.exlive.off{color:#b26a00;background:rgba(255,152,0,.12)}','.exlive.on{color:var(--up);background:'+mix('--up',10)+'}.exlive.off{color:var(--amb);background:'+mix('--warn',12)+'}')
R('.chst.on{color:#089981}','.chst.on{color:var(--up)}')
R('.wkr.pick{background:var(--tvbl,#2962ff);color:#fff}.wkr.bk{background:#e9eefc;color:#1f3fbf}','.wkr.pick{background:var(--accf);color:var(--onacc)}.wkr.bk{background:var(--accs);color:var(--acc)}')
R('.wkev.p1{background:#eef2fd}','.wkev.p1{background:var(--accs)}')
R('.msg.u{align-self:flex-end;max-width:88%;background:var(--acc);color:#fff;','.msg.u{align-self:flex-end;max-width:88%;background:var(--accf);color:var(--onacc);')
R('.lb .tp{display:flex;align-items:center;gap:12px;padding:12px 16px;color:#fff;','.lb .tp{display:flex;align-items:center;gap:12px;padding:12px 16px;color:var(--ink);')
R('border:1px solid rgba(255,255,255,.25);background:none;color:#fff;','border:1px solid rgba(255,255,255,.25);background:none;color:var(--ink);')
R('.att button{position:absolute;top:2px;right:2px;width:18px;height:18px;border-radius:9px;border:0;background:rgba(0,0,0,.6);color:#fff;','.att button{position:absolute;top:2px;right:2px;width:18px;height:18px;border-radius:9px;border:0;background:rgba(0,0,0,.6);color:var(--ink);')
R('--tvup:#089981;--tvdn:#f23645;--tvbl:#2962ff}','--tvup:var(--pro);--tvdn:var(--redt);--tvbl:var(--acc)}')
R('.rvchip.on{background:rgba(224,48,30,.1);border-color:rgba(224,48,30,.5);','.rvchip.on{background:'+mix('--red',10)+';border-color:'+mix('--red',50)+';')
R('.rvgrid i{font-style:normal;font-weight:700;color:#c62828}','.rvgrid i{font-style:normal;font-weight:700;color:var(--redt)}')
R('.rvpl.none{color:#b36200}.rvres{margin-left:auto;color:#fff;','.rvpl.none{color:var(--amb)}.rvres{margin-left:auto;color:var(--onup);')
R('.rvg.on{background:var(--acc);border-color:var(--acc);color:#fff}','.rvg.on{background:var(--accf);border-color:var(--acc);color:var(--onacc)}')
R('.dk-live.on{color:#089981}','.dk-live.on{color:var(--up)}')
R('background:#131722;color:#fff;padding:4px 8px;border-radius:4px;','background:var(--soft);color:var(--ink);padding:4px 8px;border-radius:4px;',2)
R('background:#131722;color:#fff;padding:5px 10px;border-radius:5px;','background:var(--soft);color:var(--ink);padding:5px 10px;border-radius:5px;')
R('background:#131722;color:#fff;padding:7px 12px;border-radius:6px;','background:var(--soft);color:var(--ink);padding:7px 12px;border-radius:6px;')
R('.dk-toast button{border:0;background:none;color:#7aa2ff;','.dk-toast button{border:0;background:none;color:var(--acc);')
R('.drwhint{position:absolute;left:50%;top:8px;transform:translateX(-50%);z-index:8;background:#2962ff;color:#fff;','.drwhint{position:absolute;left:50%;top:8px;transform:translateX(-50%);z-index:8;background:var(--accf);color:var(--onacc);')
R('.dk-btn.pri{background:var(--tvbl);border-color:var(--tvbl);color:#fff}','.dk-btn.pri{background:var(--accf);border-color:var(--acc);color:var(--onacc)}')
R('.mdfeed.on{color:var(--up);background:rgba(18,201,155,.10);border-color:rgba(18,201,155,.25)}','.mdfeed.on{color:var(--up);background:'+mix('--up',10)+';border-color:'+mix('--up',25)+'}')
R('.mdfeed.on i{box-shadow:0 0 0 3px rgba(18,201,155,.18)}','.mdfeed.on i{box-shadow:0 0 0 3px '+mix('--up',18)+'}')
R('.mdfeed.off{color:var(--warn);background:rgba(240,169,59,.10);border-color:rgba(240,169,59,.28)}','.mdfeed.off{color:var(--warn);background:'+mix('--warn',10)+';border-color:'+mix('--warn',28)+'}')
# chart plot surface (behind the transparent-looking chart before it loads)
R('.exbox{position:relative;height:max(560px,calc(var(--mdh) - 250px));border:1px solid var(--line);border-radius:10px;overflow:hidden;background:var(--card)}','.exbox{position:relative;height:max(560px,calc(var(--mdh) - 250px));border:1px solid var(--line);border-radius:10px;overflow:hidden;background:var(--plot)}')
# carry-forward: --faint -> --mut only in the three verified spots
R('.cal .d.out{color:var(--faint)}','.cal .d.out{color:var(--faint)}.cal .d.out.wk,.cal .d.out.pos,.cal .d.out.neg{color:var(--mut)}')
R('''(mine.length?"":' style="color:var(--faint)"')+'>'+(mine.length?fmt(s.net):"—")''','''(mine.length?"":' style="color:var(--'+(live?"mut":"faint")+')"')+'>'+(mine.length?fmt(s.net):"—")''')

# ---------- 2. JS helpers: MC (token -> rgb), U4 paint ink, tag ink
R('const DT_COL={','''/* MARKET DESK M2: MC(token) = computed colour of a CSS token (light-dark() tokens do not resolve through getPropertyValue). */
const MC=n=>{const e=document.createElement("i");e.style.color="var("+n+")";document.body.appendChild(e);const c=getComputedStyle(e).color;e.remove();return c};
const U4={m:{},cx:null,bg:null,ink:null};
function u4Rgb(c){if(!U4.cx)U4.cx=document.createElement("canvas").getContext("2d");const x=U4.cx;x.fillStyle="#010203";x.fillStyle=c;const v=x.fillStyle;if(v==="#010203"&&!/^#010203$/i.test(String(c).trim()))return null;
  if(v[0]==="#")return[1,3,5].map(i=>parseInt(v.slice(i,i+2),16));const m=v.match(/[\\d.]+/g);return m?m.slice(0,3).map(Number):null}
const u4Lum=r=>{const q=r.map(v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)});return .2126*q[0]+.7152*q[1]+.0722*q[2]};
const u4Cr=(a,b)=>{const x=u4Lum(a),y=u4Lum(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
/* U4: paint-time only. A stored colour below 3:1 on the plot is painted in the chart's light ink; the stored value is never touched. */
function u4(c){if(typeof c!=="string"||!c)return c;if(!U4.bg){U4.bg=u4Rgb(MC("--plot"));U4.ink=MC("--ink-chart")}let r=U4.m[c];if(r===undefined){const p=u4Rgb(c);r=p&&U4.bg&&u4Cr(p,U4.bg)<3?U4.ink:c;U4.m[c]=r}return r}
/* text on a filled tag: white or near-black, whichever reaches 4.5:1 */
function tgInk(bg){const p=u4Rgb(bg);if(!p)return"#fff";const w=[255,255,255],k=[5,9,14];return u4Cr(p,w)>=u4Cr(p,k)?"#fff":"#05090E"}
const DT_COL={''')
R('''<text x="'+(x0+6)+'" y="'+(y+4)+'" fill="#fff">'+esc(txt)+'</text>'}''','''<text x="'+(x0+6)+'" y="'+(y+4)+'" fill="'+tgInk(bg)+'">'+esc(txt)+'</text>'}''',2)
# U4 in the drawing renderer + swatch
R('const sel=!draft&&H.sel===d.id,c=d.color||DT_COL[d.type]||"#2962ff",X=G.X','const sel=!draft&&H.sel===d.id,c=u4(d.color||DT_COL[d.type]||"#2962ff"),X=G.X')
R('''aria-label="Colour '+c+'" aria-pressed="'+((o.color||DT_COL[o.type])===c)+'" style="background:'+c+'"''','''aria-label="'+(c==="#131722"?"Ink (shown light on dark charts)":"Colour "+c)+'" aria-pressed="'+((o.color||DT_COL[o.type])===c)+'" style="background:'+u4(c)+'"''')
# drawing host colours (handles, positions line): chart ink / plot
R('H.colors=()=>{H.ink=getComputedStyle(document.body).color;H.bg=getComputedStyle(el).backgroundColor||"#fff";if(/rgba\\(0, 0, 0, 0\\)|transparent/.test(H.bg))H.bg=getComputedStyle(document.body).backgroundColor;H.key=""};',
  'H.colors=()=>{H.ink=MC("--ink-chart");H.bg=MC("--plot");H.key=""};')

# ---------- 3. Lightweight Charts colours (Chart, Chart desk, Charts)
R('const bg=getComputedStyle(main).backgroundColor,fg=getComputedStyle(document.body).color;','const bg=MC("--plot"),fg=MC("--ink-chart");')
R('if(!CH.panes.length){const fg=getComputedStyle(document.body).color;','if(!CH.panes.length){const fg=MC("--ink-chart"),bg=MC("--plot");')
R('function dkMakeChart(){if(DK.chart||!window.LightweightCharts)return;const cs=getComputedStyle(dkEl),bg=cs.backgroundColor,fg=getComputedStyle(document.body).color;','function dkMakeChart(){if(DK.chart||!window.LightweightCharts)return;const cs=getComputedStyle(dkEl),bg=MC("--plot"),fg=MC("--ink-chart");')
R('layout:{background:{color:"transparent"},textColor:fg,fontSize:12,','layout:{background:{color:bg},textColor:fg,fontSize:12,')
R('layout:{background:{color:"transparent"},textColor:fg,fontSize:11,','layout:{background:{color:bg},textColor:fg,fontSize:11,')
R('grid:{vertLines:{color:"rgba(128,128,140,.12)"},horzLines:{color:"rgba(128,128,140,.12)"}}','grid:{vertLines:{color:MC("--grid")},horzLines:{color:MC("--grid")}}',2)
R('grid:{vertLines:{color:"rgba(128,128,140,.10)"},horzLines:{color:"rgba(128,128,140,.10)"}}','grid:{vertLines:{color:MC("--grid")},horzLines:{color:MC("--grid")}}')
R('borderColor:"rgba(128,128,140,.3)"','borderColor:MC("--line")',6)

# ---------- 4. U5 (approved)
R('"rgba(0,128,128,.4)"','"rgba(0,128,128,.81)"',3)                         # I7 opening-time verticals
R('rgba(120,123,134,.1)','rgba(120,123,134,.12)',3)                          # I6 session fill, I8 box fill, I9 box outline (decorative)
R('const BL="#2962ff",OR="#ff9800",col=L?"#089981":"#f23645";','const BL="#2962ff",BT="#5B8CFF",OR="#ff9800",col=L?"#089981":"#f23645";')
R('''stroke-dasharray="'+(da||"6 4")+'" opacity=".9"/><text x="6" y="'+(y-3)+'" fill="'+c+'" style="font-size:11px">''','''stroke-dasharray="'+(da||"6 4")+'" opacity=".9"/><text x="6" y="'+(y-3)+'" fill="'+(c===BL?BT:c)+'" style="font-size:11px">''')
R('''fill="'+BL+'" fill-opacity=".05"/><text x="'+(cl(x1)+3)+'" y="'+ty+'" fill="'+BL+'" style="font-size:11px">''','''fill="'+BL+'" fill-opacity=".09"/><text x="'+(cl(x1)+3)+'" y="'+ty+'" fill="'+BT+'" style="font-size:11px">''')
R('zone(a,z,t0,lab+" 62–79%",col,.10)','zone(a,z,t0,lab+" 62–79%",col,L?.12:.17)')
R('height="'+"'"+'+Math.max(2,Math.abs(y2-y1))+'+"'"+'" fill="#2962ff" fill-opacity=".10"/>','height="'+"'"+'+Math.max(2,Math.abs(y2-y1))+'+"'"+'" fill="#2962ff" fill-opacity=".17"/>')
R('pfa=pf===.2?".2":opF(pf),','pfa=pf===.2?".2":opF(pf),pfs=pf===.2?".27":pfa,')
R('''height="'+Math.abs(ye-ys)+'" fill="#f23645" fill-opacity="'+pfa+'"/>''','''height="'+Math.abs(ye-ys)+'" fill="#f23645" fill-opacity="'+pfs+'"/>''',1)

# ---------- 4b/4c. text legibility of stored colours, dimmed rows, desk stage surface
R('function tgInk(bg)','''/* paint-time legibility: same hue mixed toward the chart ink until `need`:1 is reached at opacity a (stored colour untouched) */
function u4m(c,a,need){if(typeof c!=="string"||!c)return c;u4(c);const k=c+"|"+a+"|"+need;let r=U4.m[k];if(r!==undefined)return r;const p=u4Rgb(c),ik=u4Rgb(U4.ink);r=c;
  if(p&&ik&&U4.bg){const bl=q=>q.map((v,i)=>v*a+U4.bg[i]*(1-a));if(u4Cr(bl(p),U4.bg)<need){for(let t=.05;t<=1.0001;t+=.05){const m=p.map((v,i)=>Math.round(v+(ik[i]-v)*t));if(u4Cr(bl(m),U4.bg)>=need){r="rgb("+m.join(",")+")";break}}}}
  U4.m[k]=r;return r}
function tgInk(bg)''')
R("""const drwLab=(x,y,txt,c,anchor)=>'<text x="'+x+'" y="'+y+'" fill="'+c+'\"'""","""const drwLab=(x,y,txt,c,anchor)=>'<text x="'+x+'" y="'+y+'" fill="'+u4m(c,1,4.5)+'\"'""")
R("""<text x="'+(x+2)+'" y="'+y+'" fill="'+c+'"'+(lo<1""","""<text x="'+(x+2)+'" y="'+y+'" fill="'+u4m(c,1,4.5)+'"'+(lo<1""")
R("""text-anchor="middle" fill="'+c+'" style="font-weight:600">""","""text-anchor="middle" fill="'+u4m(c,1,4.5)+'" style="font-weight:600">""")
R("""y="'+(y-3)+'" fill="'+lc+'" style="font-size:11px">""","""y="'+(y-3)+'" fill="'+u4m(lc,1,4.5)+'" style="font-size:11px">""")
R("""y2="'+m2+'" stroke="'+c+'" stroke-dasharray="4 4" opacity=".7"/>""","""y2="'+m2+'" stroke="'+u4m(c,.7,3)+'" stroke-dasharray="4 4" opacity=".7"/>""")
R('min-height:32px;opacity:.55}','min-height:32px;opacity:1;background:var(--tint)}')
R('.ec-day.past{opacity:.6}','.ec-day.past{opacity:1;background:var(--tint)}.ec-day.past,.ec-day.past *{color:var(--mut)}')
R('.ec-r.past{opacity:.5}','.ec-r.past{opacity:1;background:var(--tint)}.ec-r.past,.ec-r.past *{color:var(--mut)}')
R('.bact li.past{opacity:.45}','.bact li.past{opacity:1;background:var(--tint)}.bact li.past,.bact li.past *{color:var(--mut)}')
R('.lcal tr.past{opacity:.5}','.lcal tr.past{opacity:1;background:var(--tint)}.lcal tr.past,.lcal tr.past *{color:var(--mut)}')
R('.sched li.past{opacity:.5}','.sched li.past{opacity:1;background:var(--tint)}.sched li.past,.sched li.past *{color:var(--mut)}')
R('.dk-stage{position:relative;overflow:hidden}','.dk-stage{position:relative;overflow:hidden;background:var(--plot)}')

# ---------- 5. Chart desk premium/discount overlay: legible on the dark plot (chart palette)
R('stroke="#e53935" opacity=".7"','stroke="#f23645" opacity=".7"')
R('fill="#e53935" fill-opacity=".07"','fill="#f23645" fill-opacity=".07"')
R('#2e7d32','#089981',4)
R('"#c62828"','"#f23645"',2)
R('"#546e7a"','"#8B95A5"')
R('#607d8b','#8B95A5',3)
open(P,'w').write(s)
print('M2 applied. sha256',hashlib.sha256(s.encode()).hexdigest())

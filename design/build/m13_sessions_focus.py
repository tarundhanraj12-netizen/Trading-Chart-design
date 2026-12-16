"""M13 (F0 §5 row M13, F6): the Sessions card and Today's Focus in the Chart tab's right panel (Context tab), and the Chart tab's MARKETS rows
as a clean grid (the overlap seen in Tarun's 1440 screenshot). M12 and M13 are grouped in one PR (DECISIONS T-25).
Applies to app/market-desk.html only. Base: M12 rebuilt on week-match (65399da1..., branch claude/m12-m13). Asserts the base SHA, refuses to
run twice, every replacement is exact-count; any miss stops the script. Prints the result SHA.

What changes:
  1 Context tab: the Session rules block becomes the Sessions card (London 02:00-05:00 / New York 07:00-10:00 ET, the one that applies today
    highlighted = the panel's own suggestion exSugg(cur.R); then the same rule rows, icon / label / detail, the detail under its label at
    full width; the same header and legend text). Rows from cur.R, which execHtml builds as before (exRules for the chart's asset, today).
  2 Today's Focus card: today's column of the Be active grid (slActiveHtml, unchanged) per starred asset, the chart's asset first: session,
    rule hits, the 30-minute windows with their events. Read only, no checkboxes. Read from slActiveHtml's own HTML, so it cannot disagree.
  3 Be active this week: the same grid, byte for byte, in its own card, closed at first (nothing lost).
  4 The three cards are <details class="mxc"> like M12's, state in the M12 key "sfpExCards" (ses / tf / ba added only once toggled).
    Replay: both stay today's (as M12's bias and profile); a line says so while Replay is on (1 s check).
  5 MARKETS rows (M9, left column of the Chart tab): CSS only. Columns icon | name + bias arrow (ellipsis) | price (>= 56 px, grows) | % (>= 44 px,
    grows); every cell min-width:0 so the name gives way and nothing overlaps; same font sizes; row padding 5 -> 3 px.
CSS: one new <style> block "MARKET DESK M13": right-panel rules rooted at .exw2 .exrpn, MARKETS rules rooted at .mkl .mkr; tokens only.
Not changed: stored data and schemas, LWC 4.1.3, drawings, session-rule calculations (exRules, exRulesFor, exSugg, beActive, slActiveHtml are
byte-identical), news, grading, quick checks, ICT / Zones, Replay, price scale, live feed, positions, the other tabs.
"""
OLD_SD='    sd=\'<details data-exsec="ses"\'+(op("ses")?" open":"")+\'><summary>Session · \'+esc(EX.sym)+\'</summary>\'+(cur&&cur.R?\'<div class="exrules"><div class="m" style="font-size:12px;margin-bottom:4px">Session rules · \'+esc(cur.a)+\' · London 02:00–05:00 is the default; a ✗ suggests New York 07:00–10:00</div>\'+cur.R.map(r=>\'<div class="exr"><i class="\'+r[0]+\'">\'+(r[0]==="h"?"✗":r[0]==="w"?"!":r[0]==="n"?"–":"✓")+\'</i><span>\'+esc(r[1])+\'</span><span>\'+esc(r[2])+\'</span></div>\').join("")+\'<div class="m" style="font-size:11.5px;margin-top:4px">✗ rule hit · ! warning only · ✓ clear · FOMC whipsaw: after 14:00 price took both the pre-release high and low.</div></div>\':\'<p class="m">Reading the rules…</p>\')+\'</details>\'+\n      \'<details data-exsec="ba"\'+(op("ba")?" open":"")+\'><summary>Be active this week</summary>\'+slActiveHtml(wk).replace(\'<section class="card bact slact ba2"\',\'<section class="bact slact ba2 exba"\')+\'</details>\'+\n'
OLD_TOG='document.addEventListener("toggle",e=>{const t=e.target,k=t&&t.classList&&t.classList.contains("mxc")?t.dataset.exsec:"";if(k!=="mc"&&k!=="ict"||(EXCS[k]!==false)===t.open)return;/* only a real change is written */\n  EXCS[k]=t.open;try{localStorage.setItem("sfpExCards",JSON.stringify({mc:EXCS.mc!==false,ict:EXCS.ict!==false}))}catch(x){}},true);\n'
import sys,hashlib,re
P='app/market-desk.html'
BASE='65399da1649be81d72d22459dd91f5af349ce25030e3c97f7da35fac3da09474'
raw=open(P,'rb').read(); s=raw.decode('utf-8')
if 'MARKET DESK M13' in s: sys.exit('M13 already applied')
if hashlib.sha256(raw).hexdigest()!=BASE: sys.exit('base SHA mismatch: expected '+BASE+', found '+hashlib.sha256(raw).hexdigest())
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: sys.exit(f'expected {n} x {a[:100]!r}, found {c}')
    s=s.replace(a,b)
NEWCLS=['mzsy','mzb','mzw','mzhl','mzl','mzr','mzk','mzn','mzrp','mzf','mzfa','mzfc','mzo']
for c in NEWCLS:
    if ('"'+c+'"' in s) or ('"'+c+' ' in s) or (' '+c+'"' in s) or ('.'+c+'{' in s) or ('.'+c+' ' in s): sys.exit('class already in the base: '+c)
for f in ['EXCD','exCo','EXSR','exSsHtml','exTfHtml','exBaHtml','exSfRpTx','exSfRpHtml','exSfLive']:
    if re.search(r'(?<![\w$])'+f+r'(?![\w$])',s): sys.exit('name already in the base: '+f)

# ---- 1 CSS: its own <style> block after the M12 block. Right-panel rules rooted at .exw2 .exrpn; the MARKETS rows (M9 card, left
# column of the Chart tab) as a clean grid: rules rooted at .mkl .mkr (more specific than the M9 rules they override; nothing else changes)
CSS='''<style>
/* MARKET DESK M13: Sessions card and Today's Focus (right panel, Context tab; spec §5), MARKETS rows as a clean grid (Chart tab left column) */
.exw2 .exrpn .mzsy{flex:none;font-size:12px;font-weight:500;color:var(--mut)}
.exw2 .exrpn .mzb{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px}
.exw2 .exrpn .mzw{display:flex;flex-direction:column;gap:1px;min-width:0;padding:6px 8px;border:1px solid var(--line);border-radius:7px;color:var(--mut);font-variant-numeric:tabular-nums}
.exw2 .exrpn .mzw b{font-size:12.5px;font-weight:600;color:var(--ink2)}
.exw2 .exrpn .mzw span{font-size:12px}
.exw2 .exrpn .mzw em{font-style:normal;font-size:11px;font-weight:700;letter-spacing:.04em;text-transform:uppercase;color:var(--acc)}
.exw2 .exrpn .mzw.on{border-color:var(--acc);background:var(--card)}
.exw2 .exrpn .mzw.on b{color:var(--ink)}
.exw2 .exrpn .mzhl,.exw2 .exrpn .mzk,.exw2 .exrpn .mzn{margin:0;font-size:12px;line-height:1.4;color:var(--mut)}
.exw2 .exrpn .mzl{display:flex;flex-direction:column;gap:6px}
.exw2 .exrpn .mzr{display:grid;grid-template-columns:16px minmax(0,1fr);gap:6px;align-items:baseline}
.exw2 .exrpn .mzr i{font-style:normal;font-weight:700;font-size:12.5px;text-align:center}
.exw2 .exrpn .mzr i.h{color:var(--redt)}
.exw2 .exrpn .mzr i.w{color:var(--amb)}
.exw2 .exrpn .mzr i.c{color:var(--teal)}
.exw2 .exrpn .mzr i.n{color:var(--mut)}
.exw2 .exrpn .mzr>div{display:flex;flex-direction:column;gap:1px;min-width:0}
.exw2 .exrpn .mzr span{font-size:12.5px;font-weight:500;color:var(--ink)}
.exw2 .exrpn .mzr small{font-size:12px;line-height:1.4;color:var(--ink2);overflow-wrap:anywhere}
.exw2 .exrpn .mzf{display:flex;flex-direction:column;gap:4px;min-width:0}
.exw2 .exrpn .mzf+.mzf{padding-top:8px;border-top:1px solid var(--line)}
.exw2 .exrpn .mzfa{display:flex;align-items:center;gap:6px;font-size:13px}
.exw2 .exrpn .mzfa b{font-weight:700;color:var(--ink)}
.exw2 .exrpn .mzfc{display:flex;flex-direction:column;gap:3px;min-width:0;font-size:12px;color:var(--ink2)}
.exw2 .exrpn .mzfc .ld{color:var(--tealt);font-weight:700}
.exw2 .exrpn .mzfc .ny{color:var(--redt);font-weight:700}
.exw2 .exrpn .mzfc small{font-size:11.5px;line-height:1.4}
.exw2 .exrpn .mzfc .why{color:var(--redt)}
.exw2 .exrpn .mzfc .wn{color:var(--amb)}
.exw2 .exrpn .mzfc .pd{color:var(--mut)}
.exw2 .exrpn .mzfc ul{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:3px}
.exw2 .exrpn .mzfc li{font-size:12px;line-height:1.4;overflow-wrap:anywhere}
.exw2 .exrpn .mzfc .mono{color:var(--ink);font-variant-numeric:tabular-nums}
.exw2 .exrpn .mzfc .dot{display:inline-block;width:6px;height:6px;border-radius:50%;margin:0 4px 0 2px;vertical-align:1px;background:var(--line)}
.exw2 .exrpn .mzfc .dot.hi{background:var(--dn)}
.exw2 .exrpn .mzfc .dot.md{background:var(--warn)}
.exw2 .exrpn .mzf.mzo .mzfc{color:var(--mut)}
.side .mkl{padding:0 2px}
.mkl .mkr{grid-template-columns:auto max-content minmax(0,1fr) auto;gap:2px;padding:0 2px}
.side .mdlc:has(.mkc){scrollbar-width:none}
.side .mdlc:has(.mkc)::-webkit-scrollbar{display:none}
.mkl .mkr>.mkp,.mkl .mkr>.mkq{min-width:0}
.mkl .mkr>.mkp{overflow:hidden;text-overflow:ellipsis}
.mkl .mkr>.mkn{display:block}
.mkl .mkr>.mkn>.mkb{margin-left:3px;vertical-align:middle}
/* END MARKET DESK M13 */
</style>
'''
R('/* END MARKET DESK M12 */\n</style>\n</head>','/* END MARKET DESK M12 */\n</style>\n'+CSS+'</head>')

# ---- 2 the Context tab: the Session rules block and Be active this week become the Sessions, Today's Focus and Be active this week cards
NEWSD='''    const ba=slActiveHtml(wk);/* MARKET DESK M13: Sessions card (the rules below, same rows), Today's Focus (today's column of this Be active grid), Be active this week (this grid, unchanged) */
    sd=exSsHtml(cur)+exTfHtml(ba)+exBaHtml(ba)+
'''
R(OLD_SD,NEWSD)

# ---- 3 the cards' open / closed state: the M12 key also keeps ses / tf / ba
R(OLD_TOG,'''/* MARKET DESK M13: the same key also keeps the Sessions ("ses"), Today's Focus ("tf") and Be active this week ("ba") cards' state; mc / ict
   are written as before, the M13 keys only once one of them has been opened or closed; Be active this week starts closed */
const EXCD={mc:true,ict:true,ses:true,tf:true,ba:false},exCo=k=>typeof EXCS[k]==="boolean"?EXCS[k]:EXCD[k];
document.addEventListener("toggle",e=>{const t=e.target,k=t&&t.classList&&t.classList.contains("mxc")?t.dataset.exsec:"";if(!Object.prototype.hasOwnProperty.call(EXCD,k)||exCo(k)===t.open)return;/* only a real change is written */
  EXCS[k]=t.open;const o={mc:exCo("mc"),ict:exCo("ict")};for(const x of ["ses","tf","ba"])if(typeof EXCS[x]==="boolean")o[x]=EXCS[x];try{localStorage.setItem("sfpExCards",JSON.stringify(o))}catch(x){}},true);
''')

# ---- 4 the cards
JS='''/* MARKET DESK M13 (F0 §5 M13, F6): the Sessions card and Today's Focus in the right panel's Context tab (spec §5). Nothing new is computed.
   Sessions: the panel's own session-rule rows (cur.R: exRules for the chart's asset and today, built by execHtml as before), the same icons,
   labels and details, the detail under its label; the session that applies is the panel's own suggestion (exSugg: New York when a rule hits).
   Today's Focus: today's column of the Be active grid that slActiveHtml builds (session, rule hits, windows), read from its HTML, the chart's
   asset first, then the other starred assets. Be active this week: that grid, unchanged, in its own card (closed at first).
   Replay: like the Market Context card's bias and profile, both stay today's; while Replay is on a line says so (1 s check). */
const EXSR=r=>r[0]==="h"?"✗":r[0]==="w"?"!":r[0]==="n"?"–":"✓";
function exSfRpTx(k){if(!EX.rp||EX.rp.t==null)return"";const d=exDayOf(EX.rp.t),t=nyToday();
  return"Replay on "+DN3(d)+" "+d.slice(5)+": "+(k==="tf"?"this is today ("+DN3(t)+" "+t.slice(5)+"), not the replay day":"these are today’s rules ("+DN3(t)+" "+t.slice(5)+"), not the replay day’s")}
const exSfRpHtml=k=>{const t=exSfRpTx(k);return'<p class="mzn mzrp" data-mzrp="'+k+'"'+(t?"":" hidden")+'>'+esc(t)+'</p>'};
function exSsHtml(cur){const R=cur&&cur.R,ny=!!(R&&cur.g&&cur.g.ny),lab="Today";
  const w=(on,n,t)=>'<div class="mzw'+(on?" on":"")+'"><b>'+n+'</b><span>'+t+' ET</span>'+(on?'<em>'+lab+'</em>':"")+'</div>';
  return'<details class="mxc" data-exsec="ses"'+(exCo("ses")?" open":"")+'><summary class="mxh"><span class="mxt">Sessions</span><span class="mzsy">'+esc(EX.sym)+'</span>'+mxChev()+'</summary><div class="mxb">'+exSfRpHtml("ses")+
    (R?'<div class="mzb" title="London is the default; a ✗ rule suggests New York">'+w(!ny,"London","02:00–05:00")+w(ny,"New York","07:00–10:00")+'</div>'+
      '<p class="mzhl">Session rules · '+esc(cur.a)+' · London 02:00–05:00 is the default; a ✗ suggests New York 07:00–10:00</p>'+
      '<div class="mzl">'+R.map(r=>'<div class="mzr"><i class="'+r[0]+'">'+EXSR(r)+'</i><div><span>'+esc(r[1])+'</span><small>'+esc(r[2])+'</small></div></div>').join("")+'</div>'+
      '<p class="mzk">✗ rule hit · ! warning only · ✓ clear · FOMC whipsaw: after 14:00 price took both the pre-release high and low.</p>'
     :'<p class="m mzk">Reading the rules…</p>')+'</div></details>'}
function exTfHtml(ba){const a=EX.sym,T=document.createElement("template");T.innerHTML=ba;const g=T.content.querySelector(".bag");let body;
  if(!g){const p=T.content.querySelector("p");body='<p class="m mzn">'+(p?p.innerHTML:"")+'</p>'}
  else{const rows=[];let nm=null;for(const el of g.children){if(el.classList.contains("ban"))nm=el;else if(nm&&el.classList.contains("bc")&&el.classList.contains("td")){rows.push([nm,el]);nm=null}}
    const mine=rows.filter(([x])=>(x.querySelector("b")||{}).textContent===a),L=mine.concat(rows.filter(r=>mine.indexOf(r)<0));
    body=L.length?L.map(([x,c])=>'<div class="mzf'+(c.classList.contains("out")?" mzo":"")+'"><div class="mzfa">'+x.innerHTML+'</div><div class="mzfc">'+c.innerHTML+'</div></div>').join(""):'<p class="m mzn">No session today: the next windows are in Be active this week.</p>';
    if(L.length&&!mine.length)body+='<p class="m mzn">'+esc(a)+' is not starred this week: star it on the Week tab to see it here.</p>'}
  return'<details class="mxc" data-exsec="tf"'+(exCo("tf")?" open":"")+'><summary class="mxh"><span class="mxt">Today’s Focus</span>'+mxChev()+'</summary><div class="mxb">'+exSfRpHtml("tf")+body+'</div></details>'}
const exBaHtml=ba=>'<details class="mxc" data-exsec="ba"'+(exCo("ba")?" open":"")+'><summary class="mxh"><span class="mxt">Be active this week</span>'+mxChev()+'</summary><div class="mxb">'+ba.replace('<section class="card bact slact ba2"','<section class="bact slact ba2 exba"')+'</div></details>';
function exSfLive(){if(S.view!=="exec"||document.hidden)return;document.querySelectorAll("#exrpb .mzrp").forEach(p=>{const t=exSfRpTx(p.dataset.mzrp);if(p.textContent!==t)p.textContent=t;if(p.hidden!==!t)p.hidden=!t})}
setInterval(exSfLive,1000);
'''
R('setInterval(exCtxLive,1000);\n','setInterval(exCtxLive,1000);\n'+JS)

for bad in ['<details data-exsec="ses"','<details data-exsec="ba"','sd=exSsHtml(cur)+exTfHtml(ba)+exBaHtml(ba)+']:
    if s.count(bad)!=(0 if bad.startswith('<details') else 1): sys.exit('check: '+bad)
out=s.encode('utf-8'); open(P,'wb').write(out)
print('M13 applied:',hashlib.sha256(out).hexdigest())

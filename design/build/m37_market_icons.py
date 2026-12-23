#!/usr/bin/env python3
"""MARKET DESK M37 (DECISIONS T-51): perps on every tab, and one icon for every market.
- Tarun (23 Dec): "and add to all tabs like week calendar etc", "with symbols".
- The perps in his list (the star in All perps) join his markets on the Week, Calendar, Journal, Insights and Chart tabs and in the Studies
  board's Week drawer (assetsAll()). Their candles load as on the Chart tab. A perp that is the same market as a cTrader one (Nasdaq 100 =
  US100, S&P 500 = US500, gold = XAUUSD, WTI and Brent = USOIL, EUR = EURUSD …) takes that market's news, auctions, earnings, oil reports and
  session class; any other perp takes US dollar news (as any other market did).
- One icon function, mkIcon(a,px), for every market (design/build/m37_market_icons.js): cTrader markets keep their flags; a perp that is a
  cTrader market shows that icon; other perps get a drawn coin, stock tile, element symbol, flame or index badge. Week and Calendar badges
  (wtBadge, elBadge), the Chart tab and the Journal's market tiles use it.
- Perps show by name (Nasdaq 100, BTC-PERP) wherever a market's name is printed on those tabs. Contract value of a perp = 1 (lot sizes).
- Forex markets keep every name, icon, news rule and number; the Journal's tiles gain their icon. Run after M36.
"""
import hashlib, re, sys

P = 'app/market-desk.html'
BASE = 'ea10485aa5342c6e621b8e938aa75164ea33a4cbe14a9b9917e2c74b504362da'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK M37' in s: sys.exit('M37 already applied')
if hashlib.sha256(raw).hexdigest() != BASE: sys.exit('base SHA mismatch: found ' + hashlib.sha256(raw).hexdigest())


def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('expected %d match(es), found %d for: %s' % (n, c, a[:100]))
    s = s.replace(a, b)


def RIN(start, end, a, b, n):
    """replace inside the text from `start` up to `end` only"""
    global s
    i = s.index(start); j = s.index(end, i)
    part = s[i:j]; c = part.count(a)
    if c != n: sys.exit('expected %d match(es) between %s and %s, found %d for: %s' % (n, start[:30], end[:30], c, a[:80]))
    s = s[:i] + part.replace(a, b) + s[j:]


JS = open(__file__.replace('.py', '.js')).read()


def blocks(src):
    """function name -> its whole text (from its 'function' line to the line before the next top-level statement)"""
    out, cur, name = {}, [], None
    for line in src.splitlines(keepends=True):
        m = re.match(r'(?:async )?function (\w+)\(', line)
        if m or re.match(r'(?:var |document\.|setInterval|/\*)', line):
            if name: out[name] = ''.join(cur)
            name, cur = (m.group(1) if m else None), []
        if name: cur.append(line)
    if name: out[name] = ''.join(cur)
    return out


_ui = open(__file__.replace('m37_market_icons.py', 'm37_perps_ui.js')).read()
UI_HEAD = _ui[_ui.index('/* All perps: by market type'):_ui.index('function pvPickList(){')]

# ---------- the icon module and the every-tab helpers, after the perps code ----------
R('\n/* ---------- MARKET DESK M3: top bar (replaces the sidebar navigation) ---------- */',
  '\n' + JS + '\n/* ---------- MARKET DESK M3: top bar (replaces the sidebar navigation) ---------- */')

# ---------- icons ----------
R('if(pvIs(a))return pvIcon(a,px);/* MARKET DESK M35 */', 'if(pvIs(a))return mkIcon(a,px,ring);/* MARKET DESK M35, M37 */')
m = re.search(r"function pvIcon\(a,px\)\{.*?\n", s)
R(m.group(0), 'function pvIcon(a,px){return mkIcon(a,px)}/* MARKET DESK M37: the shared icon */\n')
R('function wtBadge(a,sz){sz=sz||18;', 'function wtBadge(a,sz){sz=sz||18;if(pvIs(a)){const t=mkTw(a);return t!==a?wtBadge(t,sz):mkIconSvg(a,sz)}/* MARKET DESK M37 */')
R('PV.missing=j.tradeify_missing||[];', 'PV.missing=j.tradeify_missing||[];pvKeep();')

# ---------- news, class, codes and contract value of a perp ----------
R('const wkCls=a=>/^US', 'const wkCls=a=>pvIs(a)?pvCls(a):/^US')
R('const oil=a==="USOIL"&&(ccy', 'const oil=mkTw(a)==="USOIL"&&(ccy')
R('ccys=new Set(own.concat(["USD"])),oil=a==="USOIL";', 'ccys=new Set(own.concat(["USD"])),oil=mkTw(a)==="USOIL";')
R('(ccy==="All"&&a==="USOIL")', '(ccy==="All"&&mkTw(a)==="USOIL")')
R('if(a==="USOIL"&&!EC.imp.Low)', 'if(mkTw(a)==="USOIL"&&!EC.imp.Low)')
R('DK_CV0[s]||1e5/p}', 'DK_CV0[s]||(pvIs(s)?1:1e5/p)}')
R('const mdCode=a=>a==="US500"', 'const mdCode=a=>pvIs(a)?String((PV.by[a]||{}).short||mkName(a)).slice(0,5):a==="US500"')
R('const wtCode=a=>WT_CODE[a]||', 'const wtCode=a=>pvIs(a)?String((PV.by[a]||{}).short||mkName(a)).slice(0,5):WT_CODE[a]||')

# ---------- the perps in his list join the markets of every tab ----------
R('sl=assets().filter(a=>P[a]&&P[a].star),today=nyToday()', 'sl=assetsAll().filter(a=>P[a]&&P[a].star),today=nyToday()')        # Be active (Chart, Journal)
R('L=assets().filter(a=>P[a]&&(P[a].bias||P[a].plan||P[a].star||P[a].wprof));', 'L=assetsAll().filter(a=>P[a]&&(P[a].bias||P[a].plan||P[a].star||P[a].wprof));')
R('wd=dt(today).getUTCDay(),all=assets();', 'wd=dt(today).getUTCDay(),all=assetsAll();')                                             # Chart asset menu
R('const ws=Q.wk,A=assets();', 'const ws=Q.wk,A=assetsAll();')                                                                           # Studies board drawer
R('function wkGrade(mon){const P=plans(mon),A=assets(),G=[', 'function wkGrade(mon){const P=plans(mon),A=assetsAll(),G=[')             # Week, Calendar
R('const planned=assets().filter(', 'const planned=assetsAll().filter(')                                                                 # Journal
R('const sl=assets().filter(a=>P[a]&&P[a].star);return sl.length?', 'const sl=assetsAll().filter(a=>P[a]&&P[a].star);return sl.length?')
R("'+sl.map(esc).join(\", \")+'", "'+sl.map(a=>esc(mkName(a))).join(\", \")+'")
R('assets().map(a=>{const p=P[a],mine=ex.filter(t=>t.asset===a)', 'assetsAll().map(a=>{const p=P[a],mine=ex.filter(t=>t.asset===a)')
R('''data-asset="'+esc(a)+'"><span class="t1"><span class="nm">'+esc(a)+'</span>''',
  '''data-asset="'+esc(a)+'"><span class="t1"><span style="display:inline-flex;flex:none;margin-right:6px">'+mkIcon(a,16)+'</span><span class="nm">'+esc(mkName(a))+'</span>''')
R('const pa=(S.pfa&&assets().indexOf(S.pfa)>=0)?S.pfa:(S.sel||assets()[0]);', 'const pa=(S.pfa&&assetsAll().indexOf(S.pfa)>=0)?S.pfa:(S.sel||assets()[0]);')
R('''<div class="h">Weekly profile · '+esc(pa)+'</div>''', '''<div class="h">Weekly profile · '+esc(mkName(pa))+'</div>''')
R('''assets().map(x=>'<button type="button" data-pfa="'+esc(x)+'" class="'+(x===pa?"on":"")+'">'+esc(x)+'</button>')''',
  '''assetsAll().map(x=>'<button type="button" data-pfa="'+esc(x)+'" class="'+(x===pa?"on":"")+'">'+esc(mkName(x))+'</button>')''')
R('''<option value="">All assets</option>'+assets().map(a=>'<option'+(S.fasset===a?" selected":"")+'>'+esc(a)+'</option>')''',
  '''<option value="">All assets</option>'+assetsAll().map(a=>'<option value="'+esc(a)+'"'+(S.fasset===a?" selected":"")+'>'+esc(mkName(a))+'</option>')''')   # Insights
R('''<span class="n" title="'+esc(r.k)+'">'+esc(r.k)+'</span>''', '''<span class="n" title="'+esc(mkName(r.k))+'">'+esc(mkName(r.k))+'</span>''')
R('for(const a of assets())if(!L.some(x=>x.a===a))', 'for(const a of assetsAll())if(!L.some(x=>x.a===a))')                         # Calendar order

# ---------- names where a market is printed ----------
R('''(P[a]&&P[a].star?'<i class="exst" aria-label="Starred">★</i>':"")+esc(a)+'</span>''', '''(P[a]&&P[a].star?'<i class="exst" aria-label="Starred">★</i>':"")+esc(mkName(a))+'</span>''')
R('''<i class="'+(b==="long"||b==="short"?b:"")+'"></i>'+esc(x)+'</button>''', '''<i class="'+(b==="long"||b==="short"?b:"")+'"></i>'+esc(mkName(x))+'</button>''')
RIN('const WK_RANK=', 'function weekHtml(', ">'+esc(a)+'<", ">'+esc(mkName(a))+'<", 5)                                                 # Week tab
R('label:"Plan for "+a,', 'label:"Plan for "+mkName(a),')
RIN('const WK_RANK=', 'function weekHtml(', ">'+esc(t.asset)+'<", ">'+esc(mkName(t.asset))+'<", 1)
RIN('function elCtx(', 'function ecHtml(', ">'+esc(x.a)+'<", ">'+esc(mkName(x.a))+'<", 1)                                             # Calendar tab

# ---------- a perp on the Journal tab: Remove takes it out of the perps list; it can't be renamed ----------
R('case"rmasset":saveSettings(', 'case"rmasset":if(pvIs(S.sel)){pvSetPins(pvPins().filter(x=>x!==S.sel));S.sel="";S.delAsk="";break}/* MARKET DESK M37 */saveSettings(')
R('case"dorename":{const v=', 'case"dorename":{if(pvIs(S.sel)){S.assetEdit=null;break}/* MARKET DESK M37 */const v=')

# ---------- review fixes (23 Dec): names in every text, oil, earnings and DXY for twins ----------
def region(start):
    i = s.index(start)
    j = len(s)
    for mk in ('\nfunction ', '\nasync function ', '\nconst ', '\n/*'):
        k = s.find(mk, i + 1)
        if k != -1: j = min(j, k)
    return i, j


ATTR = re.compile(r'(?:data-[\w-]+|value|id)="\'\+$')


def names_in(start):
    """inside one function: a market printed as text goes through mkName (an id in a data-/value/id attribute stays as it is)"""
    global s
    i, j = region(start)
    part = s[i:j]

    def esc_sub(m):
        pre = part[max(0, m.start() - 40):m.start()]
        return m.group(0) if ATTR.search(pre) else 'esc(mkName(' + m.group(1) + '))'
    part2 = re.sub(r'esc\((a|x\.a|C\.a|sa)\)', esc_sub, part)
    part2 = part2.replace('"+a+"', '"+mkName(a)+"').replace('return a+"', 'return mkName(a)+"').replace('esc(a+", "', 'esc(mkName(a)+", "')
    part2 = part2.replace('"+a+\'', '"+mkName(a)+\'').replace('\'+a+"', '\'+mkName(a)+"')
    if part2 == part: sys.exit('no names changed in ' + start[:40])
    s = s[:i] + part2 + s[j:]


for st in ('function slActiveHtml(', 'function wtWinTip(', 'function wtEmptyTxt(', 'function wtNoPx(', 'function wtPrim(', 'function wtMini(',
           'function wtWatch(', 'function detailHtml(', 'function elActNow(', 'function elNowLine(', 'function elNotes(', 'function elList(',
           'function elNote(', 'function elActWeek(', 'function elAct('):
    names_in(st)
R('const wtAnd=L=>L.length<2?L.join(""):L.slice(0,-1).join(", ")+" and "+L[L.length-1];',
  'const wtAnd=L=>(L=L.map(mkName),L.length<2?L.join(""):L.slice(0,-1).join(", ")+" and "+L[L.length-1]);/* MARKET DESK M37: names */')
R("'+esc(pk.join(\" and \"))+'", "'+esc(pk.map(mkName).join(\" and \"))+'")
R('sum.push(pk.length?"picks "+pk.join(" and "):"no picks")', 'sum.push(pk.length?"picks "+pk.map(mkName).join(" and "):"no picks")')
R('"Picks "+C.picks.join(" \\u00b7 ")', '"Picks "+C.picks.map(mkName).join(" \\u00b7 ")')
R('sum:esc(C.all?"All markets":C.a)', 'sum:esc(C.all?"All markets":mkName(C.a))')
R("<p class=\"mut\">Looking for '+esc(a)+'", "<p class=\"mut\">Looking for '+esc(mkName(a))+'")
R('text:pt||a+"\\n\\nNo plan for this week yet."', 'text:pt||mkName(a)+"\\n\\nNo plan for this week yet."')
R('toast(sp.star?sa+" removed from shortlist":sa+" shortlisted")', 'toast(sp.star?mkName(sa)+" removed from shortlist":mkName(sa)+" shortlisted")')
RENAME = '<button type="button" class="link" data-act="rename">Rename</button>'
R(RENAME, "'+(pvIs(a)?\"\":'" + RENAME + "')+'")
R('if(!all&&!ixs.includes(a))continue;', 'if(!all&&!ixs.includes(mkTw(a)))continue;')
R("news'+(a===\"USOIL\"?\", OPEC meetings\"", "news'+(mkTw(a)===\"USOIL\"?\", OPEC meetings\"")
R('" news"+(a==="USOIL"?", OPEC meetings"', '" news"+(mkTw(a)==="USOIL"?", OPEC meetings"')
R('.filter(Boolean),oil=a==="USOIL",trig=new Set();', '.filter(Boolean),oil=mkTw(a)==="USOIL",trig=new Set();')
R('const usdBase=a.slice(0,3)==="USD",', 'const usdBase=mkTw(a).slice(0,3)==="USD",')
R('String((PV.by[a]||{}).short||mkName(a)).slice(0,5):a==="US500"', 'String((PV.by[a]||{}).short||pvCoin(a).split(":").pop()).slice(0,5):a==="US500"')
R('String((PV.by[a]||{}).short||mkName(a)).slice(0,5):WT_CODE[a]||', 'String((PV.by[a]||{}).short||pvCoin(a).split(":").pop()).slice(0,5):WT_CODE[a]||')

# ---------- no company names on screen (Tarun, 23 Dec): the perps section, finder, names and messages ----------
OLD35 = blocks(open(__file__.replace('m37_market_icons.py', 'm35_perps.js')).read())
OLD36 = blocks(open(__file__.replace('m37_market_icons.py', 'm36_perps_markets.js')).read())
UI = blocks(open(__file__.replace('m37_market_icons.py', 'm37_perps_ui.js')).read())
for fn in ('pvName', 'pvLabel', 'pvRow', 'pvPickList'):
    R(OLD36[fn], UI[fn])
for fn in ('pvSec', 'pvNoData'):
    R(OLD35[fn], UI[fn])
R('function pvPickList(){', UI_HEAD + 'function pvPickList(){')
R('"Hyperliquid perp":"cTrader CFD"', '"Perp":"cTrader CFD"', 2)
R('PV.err="Hyperliquid has no candles for "', 'PV.err="No candles for "')

out = s.encode('utf-8'); open(P, 'wb').write(out)
print('M37 applied:', hashlib.sha256(out).hexdigest())

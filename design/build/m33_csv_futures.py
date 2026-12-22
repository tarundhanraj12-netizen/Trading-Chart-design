#!/usr/bin/env python3
"""MARKET DESK M33 (DECISIONS T-47): the Journal's CSV import reads futures prop-firm exports.
- Tarun (22 Dec) sent his trades: not a cTrader file but a futures export with Id, ContractName, EnteredAt, ExitedAt, EntryPrice,
  ExitPrice, Fees, PnL, Size, Type, TradeDay, TradeDuration, Commissions (CME contracts such as 6EZ6, MCLF7, MESZ6; times with +05:30).
- Now the import also:
  * reads joined header names (EntryPrice = entry price, ContractName = contract name, EnteredAt / ExitedAt = open / close time);
  * reads a time zone written in each time ("12/02/2026 08:31:52 +05:30");
  * tells month/day from day/month when no day is over 12 by picking the reading whose dates sit closest together, none in the future;
  * maps a futures contract to his market: ES/MES US500, NQ/MNQ US100, YM/MYM US30, CL/MCL/QM USOIL, GC/MGC XAUUSD, 6E EURUSD, 6B GBPUSD,
    6A AUDUSD, 6N NZDUSD, DX DXY, and 6J/6C/6S to USDJPY/USDCAD/USDCHF with the side and prices turned round (a long yen future is a
    short USDJPY). The contract, its own side and prices stay in the trade's note and csv block;
  * takes PnL as before fees when there is no Net column, and Net = PnL - Fees; futures P&L is in US dollars, so the $ column is filled;
  * ids "px-" + the lowest Id of a group, so the same file twice adds nothing.
Run from the repo root after M32: python3 design/build/m33_csv_futures.py
"""
import hashlib, sys

P = 'app/market-desk.html'
BASE = '88dc19ea5b8c22d130efcb91bdc003851d2db38b2ec4d3cf94cd6718d74dd6b7'
raw = open(P, 'rb').read(); s = raw.decode('utf-8')
if 'MARKET DESK M33' in s: sys.exit('M33 already applied')
if hashlib.sha256(raw).hexdigest() != BASE: sys.exit('base SHA mismatch: found ' + hashlib.sha256(raw).hexdigest())


def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('expected %d match(es), found %d for: %s' % (n, c, a[:100]))
    s = s.replace(a, b)


R('function jiSym(x){',
  '/* MARKET DESK M33: futures contracts (root + month letter + year) -> his markets; 6J, 6C, 6S are quoted the other way round */\n'
  'const JI_FUT={ES:"US500",MES:"US500",NQ:"US100",MNQ:"US100",YM:"US30",MYM:"US30",CL:"USOIL",MCL:"USOIL",QM:"USOIL",GC:"XAUUSD",MGC:"XAUUSD","6E":"EURUSD",M6E:"EURUSD","6B":"GBPUSD",M6B:"GBPUSD","6A":"AUDUSD",M6A:"AUDUSD","6N":"NZDUSD","6J":"USDJPY","6C":"USDCAD","6S":"USDCHF",DX:"DXY"},JI_INV={"6J":1,"6C":1,"6S":1};\n'
  'function jiFut(x){const c=String(x||"").toUpperCase().replace(/[^A-Z0-9]/g,""),m=/^([A-Z0-9]{1,4}?)([FGHJKMNQUVXZ])(\\d{1,2})$/.exec(c);if(!m||!JI_FUT[m[1]])return null;return{sym:JI_FUT[m[1]],inv:!!JI_INV[m[1]],c}}\n'
  'function jiSym(x){')
R('''ot:/^(opening time|open time|entry time|time opened|opened|open date|opening date)$/,ct:/^(closing time|close time|exit time|time closed|closed|close date|closing date|time)$/,''',
  '''ot:/^(opening time|open time|entry time|time opened|opened|open date|opening date|entered at|entered|entry date)$/,ct:/^(closing time|close time|exit time|time closed|closed|close date|closing date|exited at|exited|exit date|time)$/,''')
R('sym:/^(symbol|instrument|market|asset)$/', 'sym:/^(symbol|instrument|market|asset|contract name|contract)$/')
R('net:/^(net|net profit|net p&?l|net pnl|profit|p&?l|pnl|net amount)$/,',
  'net:/^(net|net profit|net p&?l|net pn ?l|net amount)$/,pl:/^(profit|p&?l|pn ?l|realized p&?l|realized pn ?l)$/,')
R('function jiHead(h){const raw=String(h||""),', 'function jiHead(h){const raw=String(h||"").replace(/([a-z])([A-Z])/g,"$1 $2"),')
R('''m=/^(\\d{1,2})[-\\/.](\\d{1,2})[-\\/.](\\d{2,4})[ T,]+(\\d{1,2}):(\\d{2})(?::(\\d{2}))?(?:\\.\\d+)?\\s*(am|pm)?$/i.exec(s);if(m)return{y:+m[3]<100?2000+(+m[3]):+m[3],a:+m[1],b:+m[2],ymd:0,h:+m[4],mi:+m[5],s:+(m[6]||0),ap:m[7]};return null}''',
  '''m=/^(\\d{1,2})[-\\/.](\\d{1,2})[-\\/.](\\d{2,4})[ T,]+(\\d{1,2}):(\\d{2})(?::(\\d{2}))?(?:\\.\\d+)?\\s*(am|pm)?\\s*(z|[+-]\\d{2}:?\\d{2})?$/i.exec(s);if(m)return{y:+m[3]<100?2000+(+m[3]):+m[3],a:+m[1],b:+m[2],ymd:0,h:+m[4],mi:+m[5],s:+(m[6]||0),ap:m[7],z:m[8]};return null}''')
R('''out.dmy=dm==null?true:dm;''',
  '''if(dm==null){const sp=v=>{let lo=Infinity,hi=-Infinity,bad=0;for(const r of rows)for(const j of [C.ot,C.ct]){const w=j!=null&&jiDT(r.c[j]);if(!w||w.ymd)continue;const t=jiMs(w,v,0);if(t==null||t>Date.now()+2*864e5){bad++;continue}if(t<lo)lo=t;if(t>hi)hi=t}return bad*1e15+(hi>=lo?hi-lo:0)};if(sp(false)<sp(true))dm=false}/* MARKET DESK M33 */
  out.dmy=dm==null?true:dm;''')
R('''const ow=jiDT(g(C.ot)),cw=jiDT(g(C.ct)),ot=ow?jiMs(ow,out.dmy,out.tz):null,ct=cw?jiMs(cw,out.dmy,out.tz):null,sym=jiSym(g(C.sym));''',
  '''const ow=jiDT(g(C.ot)),cw=jiDT(g(C.ct)),ot=ow?jiMs(ow,out.dmy,out.tz):null,ct=cw?jiMs(cw,out.dmy,out.tz):null,fu=jiFut(g(C.sym)),sym=fu?fu.sym:jiSym(g(C.sym));if(fu)out.fut=true;''')
R('''const id=g(C.id).replace(/[^\\w-]/g,"")||("r"+r.n),q=Math.abs(jiNum(g(C.q),dc)||0)||1,o=P[id]||(P[id]={pid:id,sym,side,ot:ot??ct,ct:ct??ot,q:0,ep:0,xp:0,eq:0,xq:0,net:null,gross:null,comm:null,swap:null,n:0});
    o.n++;o.q+=q;const ep=jiNum(g(C.ep),dc),xp=jiNum(g(C.xp),dc);''',
  '''const inv=!!(fu&&fu.inv),sd=inv?(side==="long"?"short":"long"):side,id=g(C.id).replace(/[^\\w-]/g,"")||("r"+r.n),q=Math.abs(jiNum(g(C.q),dc)||0)||1,o=P[id]||(P[id]={pid:id,sym,side:sd,ot:ot??ct,ct:ct??ot,q:0,ep:0,xp:0,eq:0,xq:0,net:null,gross:null,pl:null,comm:null,swap:null,n:0,fc:fu?fu.c:"",fs:side,inv,fep:jiNum(g(C.ep),dc),fxp:jiNum(g(C.xp),dc)});
    o.n++;o.q+=q;const iv=v=>v==null?null:inv?(v?1/v:null):v,ep=iv(jiNum(g(C.ep),dc)),xp=iv(jiNum(g(C.xp),dc));''')
R('''for(const k of["net","gross","comm","swap"]){const v=jiNum(g(C[k]),dc);''', '''for(const k of["net","gross","pl","comm","swap"]){const v=jiNum(g(C[k]),dc);''')
R('''    const id=num?"ct-"+ps.map(p=>+p.pid).sort((a,b)=>a-b)[0]:"csv-"+(g.sym+"-"+g.side+"-"+jiNy(g.ot)).replace(/[^\\w-]/g,"");const o=jiNy(g.ot),c=jiNy(g.ct);
    out.trades.push({id,sym:g.sym,side:g.side,open:o,close:c,entry:eq?+(ps.reduce((a,p)=>a+p.ep,0)/eq).toPrecision(8):null,exit:xq?+(ps.reduce((a,p)=>a+p.xp,0)/xq).toPrecision(8):null,
      net:sum("net"),gross:sum("gross"),comm:sum("comm"),swap:sum("swap"),volume:+ps.reduce((a,p)=>a+p.q,0).toFixed(4),positions:ps.map(p=>p.pid)})}''',
  '''    const id=num?(out.fut?"px-":"ct-")+ps.map(p=>+p.pid).sort((a,b)=>a-b)[0]:"csv-"+(g.sym+"-"+g.side+"-"+jiNy(g.ot)).replace(/[^\\w-]/g,"");const o=jiNy(g.ot),c=jiNy(g.ct);
    let net=sum("net"),gross=sum("gross");const pl=sum("pl");if(net==null&&pl!=null){if(gross==null)gross=pl;net=+(pl-(sum("comm")||0)).toFixed(2)}/* MARKET DESK M33: PnL is before fees */
    const fc=[...new Set(ps.map(p=>p.fc).filter(Boolean))];
    out.trades.push({id,sym:g.sym,side:g.side,open:o,close:c,entry:eq?+(ps.reduce((a,p)=>a+p.ep,0)/eq).toPrecision(8):null,exit:xq?+(ps.reduce((a,p)=>a+p.xp,0)/xq).toPrecision(8):null,
      net,gross,comm:sum("comm"),swap:sum("swap"),volume:+ps.reduce((a,p)=>a+p.q,0).toFixed(4),positions:ps.map(p=>p.pid),
      contracts:fc.length?fc:null,inv:ps[0].inv||false,fside:ps[0].fs,fut:fc.length?ps.map(p=>({id:p.pid,c:p.fc,side:p.fs,entry:p.fep,exit:p.fxp,size:p.q})):null})}
  if(out.fut&&!out.ccy)out.ccy="USD";/* futures P&L is in US dollars */''')
R('''let note="From CSV: closed "+(+c.slice(8,10))+" "+mo+" "+c.slice(11,16)+" New York";''',
  '''let note="From CSV"+(t.contracts?" ("+t.contracts.join(", ")+(t.inv?" "+t.fside+", recorded as "+t.sym+" "+t.side:" futures")+")":"")+": closed "+(+c.slice(8,10))+" "+mo+" "+c.slice(11,16)+" New York";''')
R('''csv:{positions:t.positions,close:t.close,volume:t.volume,gross:t.gross,swap:t.swap,commission:t.comm,net:t.net,ccy}}}''',
  '''csv:Object.assign({positions:t.positions,close:t.close,volume:t.volume,gross:t.gross,swap:t.swap,commission:t.comm,net:t.net,ccy},t.fut?{futures:t.fut}:{})}}''')
R('''<td>'+esc(t.sym)+'</td>''', '''<td>'+esc(t.sym)+(t.contracts?' <span class="jim">'+esc(t.contracts.join(", "))+'</span>':"")+'</td>''')
R('''cTrader\\u2019s History export works; so does a similar file from another platform.''', '''cTrader\\u2019s History export and futures exports (ContractName, EnteredAt, PnL) both work.''')
open(P, 'wb').write(s.encode('utf-8'))
print('M33 applied:', hashlib.sha256(s.encode('utf-8')).hexdigest())

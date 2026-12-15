import sys,math,random,importlib.util
spec=importlib.util.spec_from_file_location('b','/home/claude/mdmock/src/build.py')
# reuse icon + symbol helpers without running build's main
src=open('/home/claude/mdmock/src/build.py').read().split("src=open(sys.argv[1])")[0]
ns={};exec(src,ns)
IC,ic,FL,flag=ns['IC'],ns['ic'],ns['FL'],ns['flag']
IC['dollar']='<path d="M8 2v12M11 4.6C10.4 3.8 9.3 3.4 8 3.4c-1.9 0-3 .9-3 2.2 0 3 6 1.6 6 4.6 0 1.3-1.2 2.4-3 2.4-1.5 0-2.6-.6-3.2-1.5"/>'
IC['save']='<path d="M3 2.5h8l2.5 2.5v8.5h-10.5z"/><path d="M5.5 2.5v3h5v-3M5.5 13.5V9.5h5v4"/>'
IC['monthcal']='<rect x="2.5" y="3.5" width="11" height="10" rx="1.5"/><path d="M2.5 6.5h11M5.5 2v3M10.5 2v3"/><path d="M5.5 11.5v-2M8 11.5v-3M10.5 11.5v-1.5"/>'
IC['expandr']='<path d="M3.5 4l4 4-4 4M8.5 4l4 4-4 4"/>'
IC['chev']='<path d="M4 6.2l4 4 4-4"/>'
FL['DXY']='<rect width="20" height="20" fill="#1C3A2E"/><text x="10" y="14.2" text-anchor="middle" font-family="Inter,system-ui,sans-serif" font-size="12" font-weight="800" fill="#7EE0B5">$</text>'
ASSET={'US500':('US',),'US100':('US',),'US30':('US',),'XAUUSD':('AU',),'USOIL':('OIL',),'DXY':('DXY',),
       'EURUSD':('EU','US'),'GBPUSD':('GB','US'),'USDJPY':('US','JP'),'AUDUSD':('AU_F','US'),'USDCHF':('US','CH'),'USDCAD':('US','CA'),'NZDUSD':('NZ','US')}
FL['AU_F']='<rect width="20" height="20" fill="#012169"/><path d="M0 0l10 10M10 0L0 10" stroke="#fff" stroke-width="2"/><path d="M5 0v10M0 5h10" stroke="#fff" stroke-width="3"/><path d="M5 0v10M0 5h10" stroke="#C8102E" stroke-width="1.6"/><circle cx="5" cy="15" r="1.6" fill="#fff"/><circle cx="15" cy="6" r=".9" fill="#fff"/><circle cx="13" cy="11" r=".9" fill="#fff"/><circle cx="16.5" cy="13.5" r=".9" fill="#fff"/><circle cx="15" cy="17" r=".9" fill="#fff"/>'
FL['CH']='<rect width="20" height="20" fill="#DA291C"/><path d="M10 5v10M5 10h10" stroke="#fff" stroke-width="3.2"/>'
FL['CA']='<rect width="20" height="20" fill="#fff"/><rect width="5" height="20" fill="#D80621"/><rect x="15" width="5" height="20" fill="#D80621"/><path d="M10 5l1 2.4 1.6-.6-.5 3 1.6-.8-.3 1.6 1.3.4-2.4 2.1.3 1.4H10.6v2.3h-1.2v-2.3H7.4l.3-1.4-2.4-2.1 1.3-.4-.3-1.6 1.6.8-.5-3 1.6.6z" fill="#D80621"/>'
FL['NZ']='<rect width="20" height="20" fill="#012169"/><path d="M0 0l10 10M10 0L0 10" stroke="#fff" stroke-width="2"/><path d="M5 0v10M0 5h10" stroke="#fff" stroke-width="3"/><path d="M5 0v10M0 5h10" stroke="#C8102E" stroke-width="1.6"/><circle cx="15" cy="6" r="1" fill="#C8102E"/><circle cx="13" cy="11" r="1" fill="#C8102E"/><circle cx="16.5" cy="10" r="1" fill="#C8102E"/><circle cx="15" cy="16" r="1.1" fill="#C8102E"/>'
IDX={'US500':'500','US100':'100','US30':'30'}
def sym(code,px,ring):
    parts=ASSET[code]; w=px+4
    if len(parts)==1:
        b=''
        if code in IDX: b=(f'<span style="position:absolute;right:-3px;bottom:-3px;min-width:{round(px*.62)}px;height:{round(px*.5)}px;padding:0 2px;box-sizing:border-box;border-radius:4px;background:#1E2A44;color:#CFE0FF;font:700 {max(7,round(px*.32))}px/{round(px*.5)}px Inter,sans-serif;text-align:center;box-shadow:0 0 0 1.5px {ring}">{IDX[code]}</span>')
        return f'<span aria-hidden="true" style="position:relative;width:{w}px;height:{px}px;display:block;flex:none"><span style="position:absolute;left:0;top:0">{flag(parts[0],px)}</span>{b}</span>'
    return (f'<span aria-hidden="true" style="position:relative;width:{w}px;height:{px}px;display:block;flex:none"><span style="position:absolute;left:0;top:0">{flag(parts[0],round(px*.86))}</span>'
            f'<span style="position:absolute;right:0;bottom:-1px;border-radius:50%;box-shadow:0 0 0 1.5px {ring}">{flag(parts[1],round(px*.68))}</span></span>')
T=dict(page='#05090E',bar='#090E14',s1='#0D121A',s2='#11171F',plot='#090E14',bd='#1A212C',bd2='#232C39',t1='#F2F5F9',t2='#BBC4CE',t3='#8B95A5',
       acc='#229AFA',accf='#0A5EAF',accs='#0A2F52',sel='#11263C',up='#12C99B',upt='#27C490',chk='#10D877',dn='#F23645',zs='#3E1922',zn='#19212A',warn='#F0A93B',grid='#121821')

def page(W,H,collapsed=False,rc=False,tab='Chart',lc=False):
    big=W>=1800; k=15/13 if big else 1.0
    m=8 if big else 6; top=72 if big else 54; LW=286 if big else 212; RW=388 if big else 290
    RWe=(40 if not big else 48) if rc else RW
    LW0=LW
    if lc: LW=56 if not big else 64
    MW=W-4*m-LW-RWe; TB=62 if big else 48; RAIL=58 if big else 44; BP=(44 if big else 36) if collapsed else (250 if big else 190)
    FOC=250 if big else 190
    r=12 if big else 10; pad=16 if big else 12
    fs=lambda v:f'{round(v*k,1)}px'
    y0=top+m; cy=y0+TB+m; bpy=H-m-BP; ch=bpy-m-cy
    mx=m+LW+m; rx=mx+MW+m
    out=[]
    A=out.append
    FONT="Inter,system-ui,-apple-system,sans-serif"
    A(f'<div style="position:relative;width:{W}px;height:{H}px;background:{T["page"]};color:{T["t1"]};font-family:{FONT};font-size:{fs(13)};font-variant-numeric:tabular-nums;overflow:hidden">')
    # ---------- top bar
    A(f'<header style="position:absolute;left:0;top:0;width:{W}px;height:{top}px;background:{T["bar"]};border-bottom:1px solid {T["bd"]};display:flex;align-items:center;padding:0 {pad+4}px;box-sizing:border-box;gap:{round(18*k)}px">')
    lg=round(30*k)
    A(f'<div style="display:flex;align-items:center;gap:{round(10*k)}px;width:{LW0-pad}px;flex:none"><svg width="{lg}" height="{lg}" viewBox="0 0 30 30" aria-hidden="true"><defs><linearGradient id="lg{W}{int(collapsed)}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3AA8FF"/><stop offset="1" stop-color="#1663D6"/></linearGradient></defs><path d="M3 24L9.5 6h5L8 24zM12 24L18.5 6h5L17 24z" fill="url(#lg{W}{int(collapsed)})"/><path d="M21 24l4.5-12.5L28 24z" fill="#229AFA" opacity=".55"/></svg>'
      f'<div style="display:flex;flex-direction:column;line-height:1.15"><b style="font-size:{fs(18)};font-weight:700;letter-spacing:-.01em">Market Desk</b><span style="font-size:{fs(10.5)};color:{T["t3"]}">Trading Operating Environment</span></div></div>')
    TAB=tab
    tabs=[('week','Week'),('charts','Charts'),('calendar','Calendar'),('studies','Studies'),('chart','Chart'),('desk','Chart desk'),('journal','Journal'),('review','Review'),('insights','Insights')]
    A(f'<nav aria-label="Views" style="flex:1;display:flex;justify-content:center;gap:{round(2*k)}px;height:100%">')
    for i,t in tabs:
        act=t==TAB
        A(f'<a href="#" {"aria-current=page " if act else ""}style="position:relative;display:flex;align-items:center;gap:{round(7*k)}px;padding:0 {round(11*k)}px;margin:{round(8*k)}px 0;border-radius:8px;text-decoration:none;font-size:{fs(13)};font-weight:{600 if act else 500};color:{T["t1"] if act else T["t2"]};background:{T["accs"] if act else "transparent"}">'
          f'{ic(i,str(round(15*k)),T["acc"] if act else "currentColor")}{t}'
          +(f'<span style="position:absolute;left:{round(10*k)}px;right:{round(10*k)}px;bottom:-{round(8*k)}px;height:2px;border-radius:2px;background:{T["acc"]}"></span>' if act else '')+'</a>')
    A('</nav>')
    A(f'<div style="display:flex;align-items:center;gap:{round(14*k)}px;flex:none"><span style="display:inline-flex;align-items:center;gap:7px;height:{round(28*k)}px;padding:0 {round(11*k)}px;border-radius:999px;background:rgba(18,201,155,.10);border:1px solid rgba(18,201,155,.25);color:{T["up"]};font-size:{fs(12)};font-weight:600"><span style="width:7px;height:7px;border-radius:50%;background:{T["up"]};box-shadow:0 0 0 3px rgba(18,201,155,.18)"></span>Live · cTrader</span>'
      f'<span style="display:flex;align-items:center;gap:6px;color:{T["t2"]};font-size:{fs(12.5)}">{ic("clock",str(round(14*k)),T["t3"])}03:42 New York</span></div>')
    A('</header>')
    if tab!='Chart':
        page_other(A,W,H,k,m,top,LW,r,pad,fs);A('</div>');return '\n'.join(out)
    # ---------- left column
    lh=H-y0-m
    A_real=A
    if lc:
        left_strip(A,m,y0,LW,lh,r,k,fs)
        A=lambda x: None   # the full column is not drawn when collapsed
    A(f'<aside aria-label="Markets and workflow" style="position:absolute;left:{m}px;top:{y0}px;width:{LW}px;height:{lh}px;box-sizing:border-box;background:{T["s1"]};border:1px solid {T["bd"]};border-radius:{r}px;display:flex;flex-direction:column;overflow:hidden">')
    def sec(label,extra=''):
        return f'<div style="display:flex;justify-content:space-between;align-items:center;padding:{round(14*k)}px {pad}px {round(8*k)}px"><span style="font-size:{fs(11)};font-weight:600;letter-spacing:.06em;color:{T["t3"]}">{label}</span>{extra}</div>'
    A(sec('MARKETS',f'<button type="button" aria-label="Edit markets" style="width:{round(24*k)}px;height:{round(24*k)}px;border:0;border-radius:6px;background:none;color:{T["t2"]};display:grid;place-items:center;cursor:pointer">{ic("plus",str(round(15*k)))}</button>'))
    mk=[('US500','7,056.1','−0.07%',0,'s',1),('USOIL','78.21','+0.50%',1,'s',0),('US100','25,412.0','+0.12%',1,'s',0),('XAUUSD','2,684.30','+0.21%',1,'l',0),
        ('EURUSD','1.07952','−0.04%',0,'',0),('GBPUSD','1.28297','−0.11%',0,'',0),('USDJPY','151.42','+0.08%',1,'',0),('AUDUSD','0.65412','+0.03%',1,'',0),
        ('USDCHF','0.88931','−0.02%',0,'',0),('NZDUSD','0.59870','+0.06%',1,'',0),('US30','43,198.0','+0.12%',1,'',0)]
    rowh=round(28*k)
    A(f'<div style="display:flex;flex-direction:column;padding:0 {round(6*k)}px">')
    for s,p,c,up,b,sel in mk:
        bg=T['sel'] if sel else 'transparent'; ring=T['sel'] if sel else T['s1']
        chev=''
        if b=='s': chev=f'<span title="Weekly bias: short" style="color:{T["dn"]};font-size:{fs(7.5)};line-height:1">▼</span>'
        if b=='l': chev=f'<span title="Weekly bias: long" style="color:{T["upt"]};font-size:{fs(7.5)};line-height:1">▲</span>'
        A(f'<button type="button" style="position:relative;display:grid;grid-template-columns:auto minmax(0,1fr) {round(54*k)}px {round(40*k)}px;align-items:center;gap:{round(4*k)}px;height:{rowh}px;padding:0 {round(5*k)}px;border:0;border-radius:7px;background:{bg};color:{T["t1"]};text-align:left;cursor:pointer;font-size:{fs(12.5)}">'
          +(f'<span style="position:absolute;left:0;top:6px;bottom:6px;width:2px;border-radius:2px;background:{T["acc"]}"></span>' if sel else '')
          +f'{sym(s,round(16*k),ring)}<span style="display:flex;align-items:center;gap:4px;font-weight:600;font-size:{fs(12)}">{s}{chev}</span>'
          f'<span style="color:{T["t1"] if sel else T["t2"]};font-weight:400;font-size:{fs(12)};text-align:right">{p}</span><span style="text-align:right;font-weight:500;font-size:{fs(11)};letter-spacing:-.01em;color:{T["upt"] if up else T["dn"]}">{c}</span></button>')
    A('</div>')
    A(f'<div style="margin:{round(10*k)}px {pad}px 0;border-top:1px solid {T["bd"]}"></div>')
    A(sec('WORKFLOW · US500'))
    wf=[('Weekly bias','Short · set Fri close','done'),('Weekly profile','High not formed yet','done'),('News trigger','Core PPI 08:30','cur'),('Execution','No trade yet today','open'),('Review','After the trade','open')]
    A(f'<div style="display:flex;flex-direction:column;padding:0 {round(6*k)}px">')
    for t,sub,st in wf:
        if st=='done': mark=f'<span style="width:{round(18*k)}px;height:{round(18*k)}px;border-radius:50%;background:{T["chk"]};display:grid;place-items:center;flex:none">{ic("check",str(round(12*k)),"#05230F","2.4")}</span>'
        elif st=='cur': mark=f'<span style="width:{round(18*k)}px;height:{round(18*k)}px;border-radius:50%;box-sizing:border-box;border:2px solid {T["acc"]};flex:none;display:grid;place-items:center"><span style="width:6px;height:6px;border-radius:50%;background:{T["acc"]}"></span></span>'
        else: mark=f'<span style="width:{round(18*k)}px;height:{round(18*k)}px;border-radius:50%;box-sizing:border-box;border:1.5px solid #646E7F;flex:none"></span>'
        A(f'<button type="button" style="display:flex;align-items:center;justify-content:space-between;gap:8px;min-height:{round(34*k)}px;padding:0 {round(8*k)}px;border:0;border-radius:7px;background:{T["s2"] if st=="cur" else "transparent"};color:{T["t1"]};text-align:left;cursor:pointer">'
          f'<span style="display:flex;flex-direction:column;line-height:1.25"><span style="font-size:{fs(12.5)};font-weight:{600 if st!="open" else 500};color:{T["t1"] if st!="open" else T["t2"]}">{t}</span><span style="font-size:{fs(11)};color:{T["t3"]}">{sub}</span></span>{mark}</button>')
    A('</div>')
    A(f'<div style="margin:{round(10*k)}px {pad}px 0;border-top:1px solid {T["bd"]}"></div>')
    A(sec('QUICK LINKS'))
    A(f'<div style="display:flex;flex-direction:column;padding:0 {round(6*k)}px {round(8*k)}px">')
    for i,t in [('pen','New journal entry'),('plan','Weekly plan'),('calendar','News calendar'),('studies','Study library')]:
        A(f'<a href="#" style="display:flex;align-items:center;gap:{round(10*k)}px;height:{round(27*k)}px;padding:0 {round(8*k)}px;border-radius:7px;color:{T["t2"]};text-decoration:none;font-size:{fs(12.5)}">{ic(i,str(round(16*k)),T["t3"])}{t}</a>')
    A('</div>')
    A(f'<div style="margin-top:auto;border-top:1px solid {T["bd"]};padding:{round(6*k)}px {round(6*k)}px 0">'
      f'<button type="button" aria-expanded="false" style="display:flex;align-items:center;justify-content:space-between;width:100%;height:{round(28*k)}px;padding:0 {round(8*k)}px;border:0;border-radius:7px;background:transparent;color:{T["t2"]};font-size:{fs(12.5)};cursor:pointer">'
      f'<span style="display:flex;align-items:center;gap:{round(10*k)}px">{ic("monthcal",str(round(16*k)),T["t3"])}Calendar · month stats</span>{ic("right",str(round(13*k)),T["t3"])}</button></div>')
    A(f'<div style="padding:{round(4*k)}px {pad}px {round(10*k)}px;font-size:{fs(11)};color:{T["t3"]};line-height:1.45">Charts: ~/SFP Journal<br><a href="#" style="color:{T["acc"]};text-decoration:none;font-weight:500">Back up now</a> · last 2026-12-14</div>')
    A('</aside>')
    A=A_real
    # ---------- toolbar row (main + right)
    tw=MW+m+RWe; bh=round(32*k)
    BTN=f'display:flex;align-items:center;gap:{round(7*k)}px;height:{bh+round(8*k)}px;padding:0 {round(12*k)}px;border:1px solid {T["bd"]};border-radius:{r}px;background:{T["s1"]};color:{T["t1"]};font-size:{fs(13)};font-weight:500;cursor:pointer;flex:none'
    IBTN=f'width:{bh+round(8*k)}px;height:{bh+round(8*k)}px;border:1px solid {T["bd"]};border-radius:{r}px;background:{T["s1"]};color:{T["t2"]};display:grid;place-items:center;cursor:pointer;flex:none'
    A(f'<div role="toolbar" aria-label="Chart" style="position:absolute;left:{mx}px;top:{y0}px;width:{tw}px;height:{TB}px;box-sizing:border-box;display:flex;align-items:center;gap:{round(8*k)}px">')
    A(f'<button type="button" style="display:flex;align-items:center;gap:{round(10*k)}px;height:{TB}px;padding:0 {round(12*k)}px;box-sizing:border-box;border:1px solid {T["bd"]};border-radius:{r}px;background:{T["s1"]};color:{T["t1"]};cursor:pointer;flex:none;width:{round(176*k)}px">{sym("US500",round(24*k),T["s1"])}'
      f'<span style="display:flex;flex-direction:column;align-items:flex-start;line-height:1.2;flex:1"><b style="font-size:{fs(14)}">US500</b><span style="font-size:{fs(11)};color:{T["t3"]}">cTrader CFD</span></span>{ic("chev",str(round(14*k)),T["t3"])}</button>')
    A(f'<div style="display:flex;align-items:center;gap:{round(8*k)}px;height:{TB}px;flex:1;min-width:0">')
    A(f'<div role="group" aria-label="Timeframe" style="display:flex;gap:2px;padding:{round(4*k)}px;border-radius:{r}px;background:{T["s1"]};border:1px solid {T["bd"]};flex:none">')
    for tf in ['1m','5m','15m','1H','4H','D','W','M']:
        a=tf=='15m'
        A(f'<button type="button" style="height:{bh-8}px;min-width:{round(32*k)}px;padding:0 {round(6*k)}px;border:0;border-radius:6px;background:{T["accf"] if a else "transparent"};color:{"#fff" if a else T["t2"]};font-size:{fs(12.5)};font-weight:{600 if a else 500};cursor:pointer">{tf}</button>')
    A('</div>')
    A(f'<button type="button" style="{BTN}" aria-label="Price scale: Auto">{ic("scale",str(round(15*k)),T["t2"])}Auto{ic("chev",str(round(12*k)),T["t3"])}</button>')
    A(f'<button type="button" style="{BTN}">{ic("replay",str(round(15*k)),T["t1"])}Replay</button>')
    A(f'<button type="button" style="{BTN}">{ic("ict",str(round(15*k)),T["acc"])}ICT{ic("chev",str(round(12*k)),T["t3"])}</button>')
    A(f'<button type="button" style="{BTN}">{ic("zones",str(round(15*k)),T["dn"])}Zones{ic("chev",str(round(12*k)),T["t3"])}</button>')
    A(f'<button type="button" aria-label="Layers" style="{IBTN}">{ic("layers",str(round(16*k)))}</button>')
    A(f'<span style="flex:1"></span><button type="button" aria-label="Undo" style="{IBTN}">{ic("undo",str(round(16*k)))}</button>')
    A('</div>')
    A(f'<button type="button" aria-label="Focus mode" style="width:{TB}px;height:{TB}px;box-sizing:border-box;border:1px solid {T["bd"]};border-radius:{r}px;background:{T["s1"]};color:{T["t2"]};display:grid;place-items:center;cursor:pointer;flex:none">{ic("expand",str(round(18*k)))}</button>')
    A('</div>')
    # ---------- rail
    A(f'<nav aria-label="Drawing tools" style="position:absolute;left:{mx}px;top:{cy}px;width:{RAIL}px;height:{ch}px;box-sizing:border-box;background:{T["s1"]};border:1px solid {T["bd"]};border-radius:{r}px;display:flex;flex-direction:column;align-items:center;padding-top:{round(8*k)}px;gap:{round(2*k)}px;overflow:hidden">')
    groups=[[('cursor','Pointer',1)],[('trend','Trend line',0),('ray','Ray',0),('hline','Horizontal line',0)],[('rect','Rectangle',0),('fib','Fibonacci',0),('pos','Long / short position',0)],[('measure','Measure',0),('text','Text',0)],[('magnet','Magnet',0),('eye','Hide drawings',0),('trash','Remove all drawings',0)]]
    bs=round(32*k)
    for gi,g in enumerate(groups):
        if gi: A(f'<span style="width:{round(20*k)}px;height:1px;background:{T["bd"]};margin:{round(4*k)}px 0"></span>')
        for i,n,s in g:
            A(f'<button type="button" aria-label="{n}" title="{n}" style="width:{bs}px;height:{bs}px;border:0;border-radius:8px;background:{T["accs"] if s else "transparent"};color:{T["acc"] if s else T["t2"]};display:grid;place-items:center;cursor:pointer;flex:none">{ic(i,str(round(17*k)))}</button>')
    A(f'<span style="flex:1"></span><button type="button" aria-label="More tools" style="width:{bs}px;height:{bs}px;border:0;border-radius:8px;background:none;color:{T["t2"]};display:grid;place-items:center;margin-bottom:{round(6*k)}px;flex:none">{ic("more",str(round(17*k)))}</button></nav>')
    # ---------- chart card
    cx=mx+RAIL+m; cw=MW-RAIL-m
    A(f'<section aria-label="US500 15-minute chart" style="position:absolute;left:{cx}px;top:{cy}px;width:{cw}px;height:{ch}px;box-sizing:border-box;background:{T["plot"]};border:1px solid {T["bd"]};border-radius:{r}px;overflow:hidden">')
    A(chart_svg(cw-2,ch-2,k))
    A(f'<div style="position:absolute;left:{round(14*k)}px;top:{round(10*k)}px;display:flex;align-items:baseline;gap:{round(10*k)}px;font-size:{fs(12.5)};font-weight:500"><b style="font-size:{fs(13)};color:{T["t1"]}">US500 · 15m</b>'
      +''.join(f'<span style="color:{T["t3"]}">{l} <span style="color:{T["dn"]}">{v}</span></span>' for l,v in [('O','7,061.2'),('H','7,064.0'),('L','7,055.4'),('C','7,056.1')])
      +f'<span style="color:{T["dn"]}">−5.1 (−0.07%)</span></div>')
    A(f'<div style="position:absolute;left:{round(14*k)}px;top:{round(36*k)}px;display:flex;align-items:center;gap:{round(8*k)}px;height:{round(28*k)}px;padding:0 {round(10*k)}px;border-radius:8px;background:rgba(17,23,31,.92);border:1px solid {T["bd2"]};font-size:{fs(12)}">'
      f'{ic("bolt",str(round(13*k)),T["warn"])}<b style="color:{T["dn"]}">Sell · London</b><span style="color:{T["t2"]}">PDH buy-stop raid 7,078.2 · 3 levels agree</span>{ic("right",str(round(12*k)),T["t3"])}</div>')
    A('</section>')
    # ---------- bottom panel
    A(f'<section aria-label="Positions and trades" style="position:absolute;left:{mx}px;top:{bpy}px;width:{MW}px;height:{BP}px;box-sizing:border-box;background:{T["s1"]};border:1px solid {T["bd"]};border-radius:{r}px;overflow:hidden">')
    tbh=(BP-2) if collapsed else round(38*k)
    A(f'<div role="tablist" style="display:flex;align-items:center;gap:{round(4*k)}px;height:{tbh}px;padding:0 {round(10*k)}px;border-bottom:{"0" if collapsed else "1px solid "+T["bd"]}">')
    for t,n in [('Positions','2'),('Trades','2'),('Journal',''),('Plan',''),('News','3')]:
        a=t=='Positions' and not collapsed
        A(f'<button type="button" role="tab" aria-selected="{"true" if a else "false"}" style="position:relative;display:flex;align-items:center;gap:6px;height:{round(28*k)}px;padding:0 {round(12*k)}px;border:0;border-radius:7px;background:{T["accs"] if a else "transparent"};color:{T["t1"] if a else T["t2"]};font-size:{fs(13)};font-weight:{600 if a else 500};cursor:pointer">{t}'
          +(f'<span style="min-width:16px;height:16px;padding:0 4px;box-sizing:border-box;border-radius:8px;background:{T["s2"]};color:{T["t2"]};font-size:{fs(10.5)};display:grid;place-items:center">{n}</span>' if n else '')
          +(f'<span style="position:absolute;left:8px;right:8px;bottom:-{round(5*k)}px;height:2px;border-radius:2px;background:{T["acc"]}"></span>' if a else '')+'</button>')
    A(f'<span style="flex:1"></span><span style="font-size:{fs(12.5)};color:{T["t3"]};margin-right:{round(12*k)}px">Week R <b style="color:{T["upt"]}">+2.40</b> · P&amp;L <b style="color:{T["upt"]}">+$600</b> · 1 trade/day</span>'
      f'<button type="button" aria-label="{"Expand" if collapsed else "Collapse"} panel" aria-expanded="{"false" if collapsed else "true"}" style="width:{round(28*k)}px;height:{round(28*k)}px;border:1px solid {T["bd2"]};border-radius:7px;background:{T["s2"]};color:{T["t2"]};display:grid;place-items:center;cursor:pointer">{ic("up" if collapsed else "down",str(round(14*k)))}</button></div>')
    if not collapsed:
        cols=[('Symbol','l'),('Side','l'),('Size','r'),('Entry','r'),('Stop','r'),('Target','r'),('Open R','r'),('Status','l')]
        rows=[[('US500','sym'),('Short','dn'),('2.4 lots','r'),('7,074.0','r'),('7,082.5','r'),('7,040.5','r'),('+2.11','up'),('Open','up')],
              [('USOIL','sym'),('Short','dn'),('110','r'),('78.19','r'),('78.64','r'),('77.10','r'),('—','r'),('Planned','warn')]]
        A(f'<table style="width:100%;border-collapse:collapse;font-size:{fs(12.5)}"><thead><tr>'+''.join(f'<th style="padding:{round(9*k)}px {round(14*k)}px;text-align:{"right" if a=="r" else "left"};font-weight:500;font-size:{fs(12)};color:{T["t3"]}">{c}</th>' for c,a in cols)+'</tr></thead><tbody>')
        for rw in rows:
            A('<tr style="border-top:1px solid '+T['bd']+'">')
            for v,kind in rw:
                if kind=='sym': cell=f'<span style="display:flex;align-items:center;gap:8px;font-weight:600">{sym(v,round(18*k),T["s1"])}{v}</span>'
                elif kind=='dn': cell=f'<span style="display:inline-flex;align-items:center;gap:4px;color:{T["dn"]};font-weight:500">{ic("arrowdn",str(round(12*k)),T["dn"],"2")}{v}</span>'
                elif kind=='up': cell=f'<span style="color:{T["upt"]};font-weight:600">{v}</span>'
                elif kind=='warn': cell=f'<span style="color:{T["warn"]};font-weight:500">{v}</span>'
                else: cell=f'<span style="color:{T["t1"]}">{v}</span>'
                al='right' if kind in('r',) or (kind=='up' and v.startswith('+')) else 'left'
                A(f'<td style="padding:{round(9*k)}px {round(14*k)}px;text-align:{al}">{cell}</td>')
            A('</tr>')
        A('</tbody></table>')
    A('</section>')
    if rc:
        sw=RWe
        A(f'<aside aria-label="Context (collapsed)" style="position:absolute;left:{rx}px;top:{cy}px;width:{sw}px;height:{H-m-cy}px;box-sizing:border-box;background:{T["s1"]};border:1px solid {T["bd"]};border-radius:{r}px;display:flex;flex-direction:column;align-items:center;gap:{round(4*k)}px;padding-top:{round(6*k)}px">')
        A(f'<button type="button" aria-label="Expand the context panel" aria-expanded="false" style="width:{sw-10}px;height:{sw-10}px;border:1px solid {T["bd2"]};border-radius:7px;background:{T["s2"]};color:{T["t2"]};display:grid;place-items:center;cursor:pointer">{ic("right",str(round(13*k)),T["t2"]).replace("M6.2 4l4 4-4 4","M9.8 4l-4 4 4 4")}</button>')
        A(f'<span style="width:{sw-18}px;height:1px;background:{T["bd"]};margin:{round(4*k)}px 0"></span>')
        for i_,n_,badge in [('target','Context',''),('trend','Drawings','4'),('layers','Layers',''),('check','Today\'s Focus','2/4')]:
            A(f'<button type="button" aria-label="{n_}" title="{n_}" style="position:relative;width:{sw-10}px;height:{sw-10}px;border:0;border-radius:7px;background:transparent;color:{T["t2"]};display:grid;place-items:center;cursor:pointer">{ic(i_,str(round(16*k)))}'
              +(f'<span style="position:absolute;right:-3px;top:-2px;min-width:14px;height:13px;padding:0 3px;box-sizing:border-box;border-radius:7px;background:{T["accf"]};color:#fff;font-size:{fs(8.5)};font-weight:700;line-height:13px;text-align:center">{badge}</span>' if badge else '')+'</button>')
        A(f'<span style="flex:1"></span><span title="Weekly bias: short" style="writing-mode:vertical-rl;transform:rotate(180deg);font-size:{fs(10.5)};font-weight:700;letter-spacing:.06em;color:{T["dn"]};margin-bottom:{round(10*k)}px">US500 · SHORT</span></aside>')
        A('</div>');return '\n'.join(out)
    # ---------- right column: context panel
    rh=bpy-m-cy if True else 0
    rph=(H-m-FOC)-m-cy
    A(f'<aside aria-label="Context" style="position:absolute;left:{rx}px;top:{cy}px;width:{RW}px;height:{rph}px;box-sizing:border-box;background:{T["s1"]};border:1px solid {T["bd"]};border-radius:{r}px;display:flex;flex-direction:column;overflow:hidden">')
    A(f'<div role="tablist" style="display:flex;gap:{round(4*k)}px;padding:{round(8*k)}px {round(8*k)}px 0;border-bottom:1px solid {T["bd"]};flex:none">')
    for t in ['Context','Drawings','Layers']:
        a=t=='Context'
        A(f'<button type="button" role="tab" aria-selected="{"true" if a else "false"}" style="position:relative;height:{round(34*k)}px;padding:0 {round(12*k)}px;border:0;border-radius:7px 7px 0 0;background:{T["accs"] if a else "transparent"};color:{T["acc"] if a else T["t2"]};font-size:{fs(13)};font-weight:{600 if a else 500};cursor:pointer">{t}'
          +(f'<span style="position:absolute;left:0;right:0;bottom:0;height:2px;background:{T["acc"]}"></span>' if a else '')+'</button>')
    A(f'<span style="flex:1"></span><button type="button" aria-label="Collapse the context panel" aria-expanded="true" style="align-self:center;width:{round(26*k)}px;height:{round(26*k)}px;margin-bottom:{round(4*k)}px;border:1px solid {T["bd2"]};border-radius:7px;background:{T["s2"]};color:{T["t2"]};display:grid;place-items:center;cursor:pointer">{ic("right",str(round(13*k)),T["t2"])}</button>')
    A('</div>')
    A(f'<div style="flex:1;min-height:0;overflow:hidden;padding:{round(8*k)}px;display:flex;flex-direction:column;gap:{round(8*k)}px">')
    def card(title,body,icon=None,right=''):
        return (f'<section style="flex:none;border:1px solid {T["bd"]};border-radius:8px;background:{T["s2"]};padding:{round(10*k)}px {round(12*k)}px">'
                f'<div style="display:flex;align-items:center;justify-content:space-between;gap:8px"><span style="display:flex;align-items:center;gap:8px">'+(ic(icon,str(round(15*k)),T["acc"]) if icon else '')+f'<b style="font-size:{fs(14)};font-weight:600;white-space:nowrap">{title}</b></span><span style="display:flex;align-items:center;gap:8px">{right}{ic("up",str(round(14*k)),T["t3"])}</span></div>{body}</section>')
    kv=lambda l,v,c=None:f'<span style="color:{T["t2"]}">{l}</span><span style="text-align:right;font-weight:500;color:{c or T["t1"]}">{v}</span>'
    mc=(f'<div style="display:flex;align-items:center;gap:9px;margin-top:{round(10*k)}px">{sym("US500",round(22*k),T["s2"])}<b style="font-size:{fs(13.5)}">US500</b><span style="color:{T["t3"]};font-size:{fs(12)};white-space:nowrap">cTrader CFD</span></div>'
        f'<div style="display:flex;align-items:baseline;gap:8px;margin:{round(8*k)}px 0 {round(8*k)}px"><b style="font-size:{fs(20)};font-weight:700">7,056.1</b><span style="color:{T["dn"]};font-weight:500;font-size:{fs(13)}">−5.1 (−0.07%)</span></div>'
        f'<div style="display:grid;grid-template-columns:1fr auto;gap:{round(5*k)}px 12px;font-size:{fs(12.5)}">'+kv('Weekly high','7,089.7')+kv('Weekly low','6,984.2')+kv('Daily high','7,078.2')+kv('Daily low','7,040.5')+kv('Weekly profile','High not formed',T["t2"])+'</div>')
    A(card('Market Context',mc,right=f'<span title="Weekly bias" style="display:inline-flex;align-items:center;gap:3px;padding:2px 6px;border-radius:6px;white-space:nowrap;background:rgba(242,54,69,.12);color:{T["dn"]};font-size:{fs(10.5)};font-weight:700">{ic("arrowdn",str(round(11*k)),T["dn"],"2.2")}WEEKLY SHORT</span>'))
    ict=[('CBDR box',1),('ASIA box',1),('SD lines',1),('Weekly open',1),('Opening prices',0),('Day of week',1)]
    ib=(f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:{round(7*k)}px 10px;margin-top:{round(10*k)}px;font-size:{fs(12.5)}">'
        +''.join(f'<span style="display:flex;align-items:center;gap:7px;color:{T["t1"] if on else T["t3"]}">'+(f'<span style="width:{round(15*k)}px;height:{round(15*k)}px;border-radius:50%;background:{T["chk"]};display:grid;place-items:center">{ic("check",str(round(10*k)),"#05230F","2.6")}</span>' if on else f'<span style="width:{round(15*k)}px;height:{round(15*k)}px;border-radius:50%;box-sizing:border-box;border:1.5px solid {T["bd2"]}"></span>')+f'{n}</span>' for n,on in ict)
        +f'</div><div style="margin-top:{round(9*k)}px;padding-top:{round(8*k)}px;border-top:1px solid {T["bd"]};display:flex;justify-content:space-between;font-size:{fs(12.5)}"><span style="color:{T["t2"]}">Range profile today</span><b style="color:{T["warn"]}">CBDR</b></div>')
    A(card('ICT Everything',ib))
    rules=[('✓','Big range day: no',T['chk']),('✓','3 up / down closes: no',T['chk']),('✓','FOMC whipsaw: no',T['chk']),('!','No news in London (wildcard)',T['warn']),('✓','CBDR size within limit',T['chk']),('✓','Trend from 20:00: held',T['chk'])]
    sb=(f'<div style="display:flex;gap:4px;margin-top:{round(12*k)}px"><span style="flex:6;height:6px;border-radius:3px;background:#222A36"></span><span style="flex:3;height:6px;border-radius:3px;background:{T["acc"]}"></span><span style="flex:4;height:6px;border-radius:3px;background:#222A36"></span></div>'
        f'<div style="display:flex;justify-content:space-between;margin-top:6px;font-size:{fs(11.5)};color:{T["t2"]}"><span>Asia</span><span style="color:{T["acc"]};font-weight:600">London</span><span>New York</span></div>'
        f'<div style="display:flex;justify-content:space-between;align-items:center;margin-top:{round(8*k)}px;font-size:{fs(12.5)}"><span style="display:flex;align-items:center;gap:7px"><span style="width:8px;height:8px;border-radius:50%;background:{T["up"]}"></span><span style="white-space:nowrap">London&nbsp;<span style="color:{T["up"]}">active</span></span></span><span style="color:{T["t2"]};white-space:nowrap">02:00 – 05:00</span></div>'
        f'<div style="display:flex;flex-direction:column;gap:{round(4*k)}px;margin-top:{round(9*k)}px;padding-top:{round(8*k)}px;border-top:1px solid {T["bd"]};font-size:{fs(12)}">'
        +f'<div style="display:flex;justify-content:space-between"><span style="color:{T["t2"]}">Session rules</span><span><b style="color:{T["chk"]}">7 clear</b> <span style="color:{T["t3"]}">·</span> <b style="color:{T["warn"]}">1 warning</b></span></div>'
        +''.join(f'<div style="display:grid;grid-template-columns:14px 1fr;gap:7px"><b style="color:{c}">{mk_}</b><span style="color:{T["t2"]}">{t}</span></div>' for mk_,t,c in rules if mk_!='✓')+'</div>')
    A(card('Sessions',sb))
    A('</div></aside>')
    # ---------- Today's Focus card
    fy=H-m-FOC
    A(f'<section aria-label="Today\'s Focus" style="position:absolute;left:{rx}px;top:{fy}px;width:{RW}px;height:{FOC}px;box-sizing:border-box;background:{T["s1"]};border:1px solid {T["bd"]};border-radius:{r}px;padding:{round(12*k)}px {round(14*k)}px">')
    A(f'<div style="display:flex;align-items:center;justify-content:space-between"><span style="display:flex;align-items:center;gap:8px">{ic("target",str(round(16*k)),T["acc"])}<b style="font-size:{fs(14)}">Today\'s Focus</b></span><span style="color:{T["t2"]};font-size:{fs(12.5)}">2 / 4</span></div>')
    fc=[('Weekly bias applies','Short only','now'),('London window','02:00 – 05:00','now'),('USD Core PPI','08:00 → 08:30','next'),('One trade a day','0 of 1 taken','open')]
    A(f'<div style="display:flex;flex-direction:column;gap:{round(10*k)}px;margin-top:{round(14*k)}px;font-size:{fs(12.5)}">')
    for t,v,st in fc:
        mark={'now':f'<span style="width:{round(16*k)}px;height:{round(16*k)}px;border-radius:4px;background:{T["chk"]};display:grid;place-items:center;flex:none">{ic("check",str(round(11*k)),"#05230F","2.6")}</span>',
              'next':f'<span style="width:{round(16*k)}px;height:{round(16*k)}px;border-radius:4px;box-sizing:border-box;border:1.5px solid {T["acc"]};flex:none"></span>',
              'open':f'<span style="width:{round(16*k)}px;height:{round(16*k)}px;border-radius:4px;box-sizing:border-box;border:1.5px solid {T["bd2"]};flex:none"></span>'}[st]
        A(f'<div style="display:flex;align-items:center;gap:10px">{mark}<span style="flex:1;color:{T["t1"]}">{t}</span><span style="color:{T["up"] if st=="now" else T["t2"]}">{v}</span></div>')
    A('</div></section>')
    A('</div>')
    return '\n'.join(out)

def page_other(A,W,H,k,m,top,LW,r,pad,fs):
    y0=top+m; mx=m+LW+m; MW=W-mx-m
    A(f'<aside aria-label="Calendar and month stats" style="position:absolute;left:{m}px;top:{y0}px;width:{LW}px;height:{H-y0-m}px;box-sizing:border-box;background:{T["s1"]};border:1px solid {T["bd"]};border-radius:{r}px;display:flex;flex-direction:column;overflow:hidden">')
    A(f'<div style="display:flex;align-items:center;justify-content:space-between;padding:{round(12*k)}px {round(4*k)}px {round(6*k)}px">'
      +''.join(f'<button type="button" aria-label="{l}" style="width:{round(24*k)}px;height:{round(24*k)}px;border:0;border-radius:6px;background:none;color:{T["t2"]};cursor:pointer;font-size:{fs(13)}">{g}</button>' for g,l in [('«','Previous year'),('‹','Previous month')])
      +f'<b style="font-size:{fs(13)};white-space:nowrap">December 2026</b>'
      +''.join(f'<button type="button" aria-label="{l}" style="width:{round(24*k)}px;height:{round(24*k)}px;border:0;border-radius:6px;background:none;color:{T["t2"]};cursor:pointer;font-size:{fs(13)}">{g}</button>' for g,l in [('›','Next month'),('»','Next year')])+'</div>')
    cs=round(26*k)
    A(f'<div style="display:grid;grid-template-columns:repeat(7,{cs}px);justify-content:space-between;row-gap:{round(4*k)}px;padding:0 {round(10*k)}px;font-size:{fs(11.5)}">')
    for d in ['Mo','Tu','We','Th','Fr','Sa','Su']: A(f'<span style="text-align:center;color:{T["t3"]};font-size:{fs(10.5)}">{d}</span>')
    days=[(30,1)]+[(i,0) for i in range(1,32)]+[(1,1),(2,1),(3,1)]
    res={2:1,3:-1,8:1,9:1,10:-1,11:1}
    for n,out_ in days:
        wk= (not out_) and 14<=n<=18; today=(not out_) and n==15
        bg=T['accs'] if wk else 'transparent'
        if not out_ and n in res: bg='rgba(18,201,155,.16)' if res[n]>0 else 'rgba(242,54,69,.16)'
        col=T['t3'] if out_ else (T['upt'] if (not out_ and res.get(n)==1) else T['dn'] if (not out_ and res.get(n)==-1) else T['t1'])
        A(f'<button type="button" style="height:{cs}px;border:{"1.5px solid "+T["acc"] if today else "0"};box-sizing:border-box;border-radius:6px;background:{bg};color:{col};font-size:{fs(11.5)};font-weight:{700 if today else 500};cursor:pointer">{n}</button>')
    A('</div>')
    A(f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:{round(6*k)}px;padding:{round(12*k)}px {round(10*k)}px 0">')
    for kk,v,c in [('Month','+3.2R',T['upt']),('Trades','6',T['t1']),('Win rate','67%',T['t1']),('Avg trade','+0.53R',T['upt'])]:
        A(f'<div style="border:1px solid {T["bd"]};border-radius:8px;background:{T["s2"]};padding:{round(8*k)}px {round(10*k)}px"><div style="font-size:{fs(11)};color:{T["t3"]}">{kk}</div><div style="font-size:{fs(15)};font-weight:600;color:{c};margin-top:2px">{v}</div></div>')
    A('</div>')
    A(f'<div style="margin-top:auto;padding:{round(8*k)}px {pad}px {round(10*k)}px;font-size:{fs(11)};color:{T["t3"]};line-height:1.5;border-top:1px solid {T["bd"]}">Green and red days show that day\'s result.<br>Charts: ~/SFP Journal<br><a href="#" style="color:{T["acc"]};text-decoration:none;font-weight:500">Back up now</a> · last 2026-12-14</div></aside>')
    # main: existing Week tab layout, dark
    A(f'<main style="position:absolute;left:{mx}px;top:{y0}px;width:{MW}px;height:{H-y0-m}px;box-sizing:border-box;overflow:hidden;padding:{round(8*k)}px {round(4*k)}px 0">')
    A(f'<div style="display:flex;align-items:flex-end;justify-content:space-between;gap:12px"><div><div style="font-size:{fs(12)};color:{T["t3"]}">Weekly prep and executions</div><h1 style="margin:2px 0 0;font-size:{fs(24)};font-weight:700;letter-spacing:-.01em">Week of 14–18 Dec 2026</h1></div>'
      f'<div style="display:flex;gap:8px;align-items:center"><span style="display:flex;align-items:center;gap:14px;height:{round(34*k)}px;padding:0 {round(12*k)}px;border:1px solid {T["bd"]};border-radius:999px;background:{T["s1"]};color:{T["t1"]};font-size:{fs(13)}">‹ <b style="font-weight:500">This week</b> ›</span>'
      f'<span style="display:flex;gap:2px;padding:3px;border:1px solid {T["bd"]};border-radius:999px;background:{T["s1"]};font-size:{fs(13)}"><b style="padding:4px 10px;border-radius:999px;background:{T["accf"]};color:#fff">$</b><span style="padding:4px 10px;color:{T["t2"]}">R</span></span>'
      f'<span style="display:flex;align-items:center;gap:6px;height:{round(34*k)}px;padding:0 {round(12*k)}px;border:1px solid {T["bd"]};border-radius:999px;background:{T["s1"]};color:{T["acc"]};font-size:{fs(13)};font-weight:500">✦ Show Claude</span></div></div>')
    A(f'<div style="display:grid;grid-template-columns:repeat(6,1fr);gap:{round(8*k)}px;margin-top:{round(12*k)}px">')
    for kk,v in [('Net','—'),('Trades','0'),('Win rate','—'),('Avg trade','—'),('Profit factor','—'),('Assets planned','7/13')]:
        A(f'<div style="border:1px solid {T["bd"]};border-radius:{r}px;background:{T["s1"]};padding:{round(10*k)}px {round(12*k)}px"><div style="font-size:{fs(12)};color:{T["t3"]}">{kk}</div><div style="font-size:{fs(20)};font-weight:600;margin-top:4px">{v}</div></div>')
    A('</div>')
    ev=[('Mon 14','08:30','CAD','CPI m/m','−0.4%','0.2%',2),('','08:30','CAD','Median CPI y/y','2.1%','2.0%',2),('Tue 15','02:00','GBP','Unemployment Rate','4.6%','4.6%',3),('','02:00','GBP','Average Earnings Index 3m/y','3.4%','3.6%',2),
        ('','08:30','USD','Core PPI m/m','0.2%','0.3%',3),('','08:30','USD','PPI m/m','−0.2%','0.3%',3),('','14:20','CAD','BOC Gov Macklem Speaks','','',2),('Wed 16','02:00','GBP','CPI y/y','3.7%','3.6%',3),
        ('','03:15','EUR','French Flash Manufacturing PMI','48.0','47.9',2),('','03:30','EUR','German Flash Manufacturing PMI','54.8','55.0',2),('','04:30','GBP','Flash Manufacturing PMI','52.9','52.7',2),('','08:30','USD','Core Retail Sales m/m','−0.1%','0.6%',3),
        ('','08:30','USD','Retail Sales m/m','0.0%','0.2%',3),('','16:45','NZD','GDP q/q','0.5%','0.2%',2),('','19:30','AUD','Employment Change','20.5K','−43.5K',3),('Thu 17','06:15','EUR','EU Economic Summit','','',2)]
    A(f'<section style="margin-top:{round(10*k)}px;border:1px solid {T["bd"]};border-radius:{r}px;background:{T["s1"]};padding:{round(12*k)}px {round(14*k)}px;height:100%;box-sizing:border-box"><div style="display:flex;align-items:baseline;gap:12px"><b style="font-size:{fs(14)}">Economic calendar</b><a href="#" style="color:{T["acc"]};text-decoration:none;font-size:{fs(12.5)}">Show your screenshot</a></div>')
    A(f'<table style="width:100%;border-collapse:collapse;margin-top:{round(8*k)}px;font-size:{fs(12.5)}"><tbody>')
    for d,t,c,n,f_,p_,imp in ev:
        dot=T['dn'] if imp==3 else T['warn']
        A(f'<tr style="border-top:1px solid {T["bd"]}"><td style="padding:{round(6*k)}px 6px;width:{round(56*k)}px;font-weight:600">{d}</td><td style="padding:{round(6*k)}px 6px;color:{T["t2"]};width:{round(52*k)}px">{t}</td><td style="padding:0 6px;width:{round(64*k)}px"><span style="display:inline-block;width:7px;height:7px;border-radius:2px;background:{dot};margin-right:7px"></span>{c}</td><td style="padding:0 6px;color:{T["t1"]}">{n}</td><td style="padding:0 6px;text-align:right;color:{T["t3"]}">{("F "+f_) if f_ else ""}</td><td style="padding:0 6px;text-align:right;color:{T["t3"]}">{("P "+p_) if p_ else ""}</td></tr>')
    A('</tbody></table></section></main>')

def left_strip(A,m,y0,LW,lh,r,k,fs):
    bw=LW-12
    A(f'<aside aria-label="Markets and workflow (collapsed)" style="position:absolute;left:{m}px;top:{y0}px;width:{LW}px;height:{lh}px;box-sizing:border-box;background:{T["s1"]};border:1px solid {T["bd"]};border-radius:{r}px;display:flex;flex-direction:column;align-items:center;padding-top:{round(6*k)}px;gap:{round(2*k)}px;overflow:hidden">')
    A(f'<button type="button" aria-label="Expand markets and workflow" aria-expanded="false" title="Expand markets and workflow" style="width:{bw}px;height:{round(28*k)}px;border:1px solid {T["bd2"]};border-radius:7px;background:{T["s2"]};color:{T["t2"]};display:grid;place-items:center;cursor:pointer;flex:none">{ic("expandr",str(round(14*k)))}</button>')
    lab=lambda t:f'<span style="font-size:{fs(9)};line-height:{round(12*k)}px;height:{round(12*k)}px;font-weight:700;letter-spacing:.08em;color:{T["t3"]};margin:{round(7*k)}px 0 {round(2*k)}px;flex:none">{t}</span>'
    A(lab('MARKETS'))
    mk=[('US500','7,056.1','−0.07%','s',1),('USOIL','78.21','+0.50%','s',0),('US100','25,412.0','+0.12%','s',0),('XAUUSD','2,684.30','+0.21%','l',0),('EURUSD','1.07952','−0.04%','',0),('GBPUSD','1.28297','−0.11%','',0),
        ('USDJPY','151.42','+0.08%','',0),('AUDUSD','0.65412','+0.03%','',0),('USDCHF','0.88931','−0.02%','',0),('NZDUSD','0.59870','+0.06%','',0),('US30','43,198.0','+0.12%','',0)]
    for sy,p,c,b,sel in mk:
        bias={'s':' · weekly short','l':' · weekly long'}.get(b,'')
        mark=''
        if b: mark=f'<span aria-hidden="true" style="position:absolute;right:2px;top:2px;font-size:{fs(8.5)};line-height:1;color:{"#FF5C66" if b=="s" else T["upt"]}">{"▼" if b=="s" else "▲"}</span>'
        code={'US500':'500','US100':'100','US30':'US30','XAUUSD':'XAU','USOIL':'OIL'}.get(sy,sy[:3] if not sy.startswith('USD') else sy[3:])
        A(f'<button type="button" aria-label="{sy} {p} {c}{bias}" title="{sy}  {p}  {c}{bias}" style="position:relative;width:{bw}px;height:{round(32*k)}px;border:0;border-radius:7px;background:{T["sel"] if sel else "transparent"};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;cursor:pointer;flex:none">'
          +(f'<span style="position:absolute;left:0;top:5px;bottom:5px;width:2px;border-radius:2px;background:{T["acc"]}"></span>' if sel else '')
          +f'{(flag(ASSET[sy][0],round(16*k)) if sy in IDX else sym(sy,round(16*k),T["sel"] if sel else T["s1"]))}<span style="font-size:{fs(9.5)};line-height:{round(12*k)}px;height:{round(12*k)}px;font-weight:600;color:{T["t1"] if sel else T["t2"]};letter-spacing:.01em;white-space:nowrap">{code}</span>{mark}</button>')
    A(f'<span style="width:{bw-8}px;height:1px;background:{T["bd"]};margin-top:{round(6*k)}px;flex:none"></span>')
    A(lab('FLOW'))
    wf=[('Weekly bias','done'),('Weekly profile','done'),('News trigger','cur'),('Execution','open'),('Review','open')]
    for i,(t,st) in enumerate(wf,1):
        if st=='done': mk_=f'<span style="width:{round(20*k)}px;height:{round(20*k)}px;border-radius:50%;background:{T["chk"]};display:grid;place-items:center">{ic("check",str(round(12*k)),"#05230F","2.4")}</span>'
        elif st=='cur': mk_=f'<span style="width:{round(20*k)}px;height:{round(20*k)}px;border-radius:50%;box-sizing:border-box;border:2px solid {T["acc"]};display:grid;place-items:center;color:{T["acc"]};font-size:{fs(10)};font-weight:700">{i}</span>'
        else: mk_=f'<span style="width:{round(20*k)}px;height:{round(20*k)}px;border-radius:50%;box-sizing:border-box;border:1.5px solid #646E7F;display:grid;place-items:center;color:{T["t3"]};font-size:{fs(10)};font-weight:600">{i}</span>'
        A(f'<button type="button" aria-label="Step {i}: {t}" title="{i} · {t}" style="width:{bw}px;height:{round(26*k)}px;border:0;border-radius:7px;background:{T["s2"] if st=="cur" else "transparent"};display:grid;place-items:center;cursor:pointer;flex:none">{mk_}</button>')
    A(f'<span style="width:{bw-8}px;height:1px;background:{T["bd"]};margin-top:{round(6*k)}px;flex:none"></span>')
    A(lab('LINKS'))
    for i_,t in [('pen','New journal entry'),('plan','Weekly plan'),('calendar','News calendar'),('studies','Study library')]:
        A(f'<a href="#" aria-label="{t}" title="{t}" style="width:{bw}px;height:{round(26*k)}px;border-radius:7px;color:{T["t3"]};display:grid;place-items:center;flex:none">{ic(i_,str(round(16*k)))}</a>')
    A('<span style="flex:1"></span>')
    A(f'<button type="button" aria-label="Calendar and month stats" title="Calendar · month stats" style="width:{bw}px;height:{round(28*k)}px;border:0;border-radius:7px;background:transparent;color:{T["t2"]};display:grid;place-items:center;cursor:pointer;flex:none">{ic("monthcal",str(round(16*k)))}</button>')
    A(f'<button type="button" aria-label="Back up now, last 2026-12-14" title="Back up now · last 2026-12-14 · Charts: ~/SFP Journal" style="width:{bw}px;height:{round(28*k)}px;border:0;border-radius:7px;background:transparent;color:{T["acc"]};display:grid;place-items:center;cursor:pointer;flex:none;margin-bottom:{round(6*k)}px">{ic("save",str(round(16*k)))}</button>')
    A('</aside>')

def chart_svg(w,h,k):
    AX=round(66*k); TA=round(28*k); pw=w-AX; ph=h-TA
    rnd=random.Random(7)
    top,bot=7096,7028
    Y=lambda p:round((top-p)/(top-bot)*ph,1)
    n=110; bw=pw/ (n+6); p=7044; path=[]
    for i in range(n):
        d=0.55 if i<40 else 0.15 if i<58 else 0.65 if i<72 else -0.95
        p+=d+(rnd.random()-.5)*3.0; path.append(p)
    j0=72; dlt=7056.1-path[-1]
    for i in range(j0,n): path[i]+=dlt*(i-j0+1)/(n-j0)
    s=[f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="display:block" aria-hidden="true">',f'<rect width="{w}" height="{h}" fill="{T["plot"]}"/>']
    for q in range(7032,7096,8):
        y=Y(q); s.append(f'<line x1="0" x2="{pw}" y1="{y}" y2="{y}" stroke="{T["grid"]}"/><text x="{pw+10}" y="{y+4}" fill="{T["t2"]}" font-size="{round(11.5*k,1)}" font-family="Inter,sans-serif">{q:,}.0</text>')
    X=lambda i:round(6+i*bw,1)
    lon0,lon1=X(42),X(54)
    s.append(f'<rect x="{lon0}" y="0" width="{lon1-lon0}" height="{ph}" fill="{T["acc"]}" fill-opacity=".05"/>')
    s.append(f'<text x="{lon0+6}" y="{ph-8}" fill="#5D8FD0" font-size="{round(11*k,1)}" font-family="Inter,sans-serif">London 02:00–05:00</text>')
    cb=(X(26),Y(7064),X(40),Y(7055))
    s.append(f'<rect x="{cb[0]}" y="{cb[1]}" width="{cb[2]-cb[0]}" height="{cb[3]-cb[1]}" fill="{T["warn"]}" fill-opacity=".06" stroke="{T["warn"]}" stroke-opacity=".45" stroke-dasharray="3 3"/><text x="{cb[0]+4}" y="{cb[1]-6}" fill="{T["warn"]}" font-size="{round(11*k,1)}" font-family="Inter,sans-serif">CBDR</text>')
    zx=X(68); s.append(f'<rect x="{zx}" y="{Y(7083)}" width="{pw-zx}" height="{Y(7074)-Y(7083)}" fill="{T["zs"]}" fill-opacity=".9"/><text x="{pw-8}" y="{Y(7083)+15*k}" text-anchor="end" fill="#F08A93" font-size="{round(11*k,1)}" font-family="Inter,sans-serif">Sell zone · PDH raid + CBDR 1–2 SD</text>')
    fz=X(84); s.append(f'<rect x="{fz}" y="{Y(7052)}" width="{pw-fz}" height="{Y(7047)-Y(7052)}" fill="{T["zn"]}" stroke="#2A3340"/><text x="{pw-8}" y="{Y(7052)+14*k}" text-anchor="end" fill="{T["t2"]}" font-size="{round(11*k,1)}" font-family="Inter,sans-serif">FVG</text>')
    for lv,lab in [(7078.2,'PDH'),(7040.5,'PDL')]:
        y=Y(lv); s.append(f'<line x1="0" x2="{pw}" y1="{y}" y2="{y}" stroke="{T["t1"]}" stroke-opacity=".55" stroke-dasharray="7 6"/><text x="{pw-8}" y="{y-6}" text-anchor="end" fill="{T["t1"]}" font-size="{round(11.5*k,1)}" font-weight="600" font-family="Inter,sans-serif">{lab}</text>')
    y=Y(7060); s.append(f'<line x1="0" x2="{pw}" y1="{y}" y2="{y}" stroke="#8F7CFF" stroke-opacity=".55"/><text x="8" y="{y-6}" fill="#A597FF" font-size="{round(11*k,1)}" font-family="Inter,sans-serif">Weekly open</text>')
    prev=7044; cwid=max(2,bw*.62)
    for i,c in enumerate(path):
        o=prev; hi=max(o,c)+rnd.random()*2; lo=min(o,c)-rnd.random()*2; col=T['up'] if c>=o else T['dn']; x=X(i)
        s.append(f'<line x1="{x+cwid/2:.1f}" x2="{x+cwid/2:.1f}" y1="{Y(hi)}" y2="{Y(lo)}" stroke="{col}"/><rect x="{x:.1f}" y="{Y(max(o,c))}" width="{cwid:.1f}" height="{max(1,abs(Y(o)-Y(c))):.1f}" fill="{col}"/>');prev=c
    last=path[-1]; y=Y(last); lc=T['dn'] if path[-1]<path[-2] else T['up']
    s.append(f'<line x1="0" x2="{pw}" y1="{y}" y2="{y}" stroke="{lc}" stroke-dasharray="2 3" stroke-opacity=".8"/><rect x="{pw+2}" y="{y-10*k}" width="{AX-6}" height="{round(20*k)}" rx="4" fill="{lc}"/><text x="{pw+9}" y="{y+4*k}" fill="#fff" font-size="{round(11.5*k,1)}" font-weight="600" font-family="Inter,sans-serif">{last:,.1f}</text>')
    s.append(f'<line x1="{pw}" x2="{pw}" y1="0" y2="{h}" stroke="{T["bd"]}"/><line x1="0" x2="{w}" y1="{ph}" y2="{ph}" stroke="{T["bd"]}"/>')
    for i,t in [(0,'18:00'),(14,'21:00'),(28,'Tue 15'),(42,'02:00'),(56,'05:00'),(70,'08:00'),(84,'11:00'),(98,'14:00')]:
        s.append(f'<text x="{X(i)}" y="{ph+18*k}" fill="{T["t2"]}" font-size="{round(11.5*k,1)}" font-weight="{600 if "Tue" in t else 400}" font-family="Inter,sans-serif">{t}</text>')
    s.append('</svg>');return ''.join(s)

def doc(W,H,collapsed,title,rc=False,tab='Chart',lc=False):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>body{{margin:0;background:#05090E}} button{{font:inherit}} a:hover{{color:#F2F5F9}}</style>
</helmet>
{page(W,H,collapsed,rc,tab,lc)}
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{W},"height":{H}}}}}'>
class Component extends DCLogic {{ renderVals(){{ return {{}} }} }}
</script>
</body>
</html>
'''
import os,json
P='/home/claude/mdmock/project'
boards=[('Main.dc.html',1920,1080,False,False,'Chart','Market Desk · 1920×1080',False),('Desk-1440.dc.html',1440,900,False,False,'Chart','1440×900 · all panels open',False),
 ('Desk-1440-collapsed.dc.html',1440,900,True,False,'Chart','1440×900 · bottom collapsed',False),('Desk-1440-right.dc.html',1440,900,False,True,'Chart','1440×900 · right collapsed',False),
 ('Desk-1440-both.dc.html',1440,900,True,True,'Chart','1440×900 · both collapsed',False),('Week-1440.dc.html',1440,900,False,False,'Week','Week tab · 1440×900 (U6)',False),
 ('U11-open.dc.html',1440,900,False,False,'Chart','U11 · all three columns open',False),('U11-left.dc.html',1440,900,False,False,'Chart','U11 · left collapsed',True),
 ('U11-left-right.dc.html',1440,900,False,True,'Chart','U11 · left + right collapsed',True),('U11-all.dc.html',1440,900,True,True,'Chart','U11 · left + right + bottom collapsed',True),('U11-left-bottom.dc.html',1440,900,True,False,'Chart','U11 · left + bottom collapsed',True)]
for f,W,H,c,rc,tab,t,lc in boards: open(f'{P}/{f}','w').write(doc(W,H,c,t,rc,tab,lc))
print('ok',[os.path.getsize(f'{P}/{b[0]}') for b in boards])

def u5_panel(w,h,bg,variant,title,sub):
    # variant: dict with keys v_a (verticals alpha), o_a (outline alpha), wm_a (watermark alpha), f_a (box fill alpha), teal
    rnd=random.Random(3); top,bot=1.0900,1.0780; Y=lambda p:round((top-p)/(top-bot)*(h-40)+30,1)
    n=72; bw=(w-60)/n; X=lambda i:round(8+i*bw,1); p=1.0830; path=[]
    for i in range(n):
        d=-0.00003 if i<24 else 0.00002 if i<44 else 0.00006 if i<56 else -0.00004
        p+=d+(rnd.random()-.5)*0.0007; path.append(p)
    up,dn=('#089981','#f23645')
    gr='#787b86'
    s=[f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="display:block;border-radius:10px" aria-hidden="true"><rect width="{w}" height="{h}" fill="{bg}"/>']
    # CBDR box (i 6..22) and ASIA box (i 22..40)
    def box(i0,i1,hi,lo,lab):
        x0,x1=X(i0),X(i1); y0,y1=Y(hi),Y(lo)
        s.append(f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="{gr}" fill-opacity="{variant["f_a"]}" stroke="{gr}" stroke-opacity="{variant["o_a"]}"/>')
        fs=min(28,(x1-x0)/len(lab)*1.4,(y1-y0)*.6)
        s.append(f'<text x="{(x0+x1)/2}" y="{(y0+y1)/2+fs/3}" text-anchor="middle" fill="#808080" fill-opacity="{variant["wm_a"]}" font-size="{fs:.1f}" font-family="Inter,sans-serif">{lab}</text>')
    box(6,22,1.0846,1.0826,'CBDR'); box(22,40,1.0842,1.0818,'ASIA')
    for i in (44,57,61):
        x=X(i); s.append(f'<line x1="{x}" x2="{x}" y1="0" y2="{h}" stroke="{variant["teal"]}" stroke-opacity="{variant["v_a"]}"/>')
    prev=1.0830
    for i,c in enumerate(path):
        o=prev; hi=max(o,c)+rnd.random()*0.0003; lo=min(o,c)-rnd.random()*0.0003; col=up if c>=o else dn; x=X(i); cw=bw*.6
        s.append(f'<line x1="{x+cw/2:.1f}" x2="{x+cw/2:.1f}" y1="{Y(hi)}" y2="{Y(lo)}" stroke="{col}"/><rect x="{x:.1f}" y="{Y(max(o,c))}" width="{cw:.1f}" height="{max(1,abs(Y(o)-Y(c))):.1f}" fill="{col}"/>');prev=c
    s.append('</svg>')
    tc='#0B0F17' if bg=='#FFFFFF' else T['t1']
    return (f'<div style="display:flex;flex-direction:column;gap:6px"><div style="display:flex;align-items:baseline;gap:10px"><b style="font-size:15px;color:{T["t1"]}">{title}</b><span style="font-size:12px;color:{T["t2"]}">{sub}</span></div>'
            +''.join(s)+'</div>')

def page_u5(W,H):
    pw,ph=(W-3*24)//2,(H-190)//2
    V=[('#FFFFFF',dict(v_a=.40,o_a=.10,wm_a=.20,f_a=.10,teal='#008080'),'1 · Today, light chart','verticals 1.77:1 · box outline 1.12:1 · watermark 1.26:1 (all below threshold today)'),
       (T['plot'],dict(v_a=.47,o_a=.12,wm_a=.20,f_a=.12,teal='#008080'),'2 · Dark, faint look preserved','verticals 1.77:1 · outline 1.12:1 · watermark 1.26:1, same strength as today'),
       (T['plot'],dict(v_a=.81,o_a=.12,wm_a=.20,f_a=.12,teal='#008080'),'3 · PROPOSED','verticals 3.02:1 (meets 3:1) · outline + watermark decorative'),
       (T['plot'],dict(v_a=.81,o_a=.74,wm_a=.95,f_a=.12,teal='#008080'),'4 · Every element at its threshold','verticals 3.02:1 · outline 3.0:1 · watermark 4.5:1')]
    out=[f'<div style="width:{W}px;height:{H}px;box-sizing:border-box;padding:24px;background:{T["page"]};font-family:Inter,system-ui,sans-serif;color:{T["t1"]}">',
         f'<div style="font-size:20px;font-weight:700">U5 trade-off · ICT opening-time verticals, CBDR/ASIA box outline, box watermark</div>',
         f'<div style="font-size:13px;color:{T["t2"]};margin:6px 0 16px">Same candles and ICT geometry in every panel; only colour opacity changes. Contrast measured against each panel\'s background.</div>',
         f'<div style="display:grid;grid-template-columns:{pw}px {pw}px;gap:20px 24px">']
    for bg,v,t,sub in V: out.append(u5_panel(pw,ph,bg,v,t,sub))
    out.append('</div></div>');return '\n'.join(out)

def doc_raw(W,H,title,body):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>body{{margin:0;background:#05090E}}</style>
</helmet>
{body}
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{W},"height":{H}}}}}'>
class Component extends DCLogic {{ renderVals(){{ return {{}} }} }}
</script>
</body>
</html>
'''
open(f'{P}/U5-tradeoff.dc.html','w').write(doc_raw(1440,900,'U5 colour trade-off',page_u5(1440,900)))
print('u5 ok')

import re,sys
IC={
'week':'<rect x="2.5" y="3.5" width="11" height="10" rx="1.5"/><path d="M2.5 6.5h11M5.5 2v3M10.5 2v3M5 9.5h6"/>',
'charts':'<rect x="2.5" y="2.5" width="4.5" height="4.5" rx="1"/><rect x="9" y="2.5" width="4.5" height="4.5" rx="1"/><rect x="2.5" y="9" width="4.5" height="4.5" rx="1"/><rect x="9" y="9" width="4.5" height="4.5" rx="1"/>',
'calendar':'<rect x="2.5" y="3.5" width="11" height="10" rx="1.5"/><path d="M2.5 6.5h11M5.5 2v3M10.5 2v3"/><path d="M5 9.2h.01M8 9.2h.01M11 9.2h.01M5 11.5h.01M8 11.5h.01" stroke-width="2"/>',
'studies':'<path d="M8 4.2C6.6 3.2 4.6 2.8 2.5 2.8v9.7c2.1 0 4.1.4 5.5 1.4 1.4-1 3.4-1.4 5.5-1.4V2.8c-2.1 0-4.1.4-5.5 1.4zM8 4.2v9.7"/>',
'chart':'<path d="M2.5 2.5v11h11"/><path d="M4.8 10.2l2.7-3 2 1.8 3.8-4.6"/>',
'desk':'<rect x="1.8" y="2.5" width="12.4" height="8.5" rx="1.3"/><path d="M6 14h4M8 11v3M4.3 8.6l2.3-2.4 1.9 1.4 3.2-3.2"/>',
'journal':'<rect x="3" y="2" width="9.5" height="12" rx="1.3"/><path d="M5.5 5h4.5M5.5 7.8h4.5M5.5 10.6h2.6"/>',
'review':'<path d="M13.2 8a5.2 5.2 0 1 1-1.6-3.8"/><path d="M13.3 2.3v2.6h-2.6"/>',
'insights':'<path d="M3 13.5V9.5M6.5 13.5V5.5M10 13.5V8M13.5 13.5V3"/>',
'search':'<circle cx="7" cy="7" r="4.5"/><path d="M10.4 10.4l3.3 3.3"/>',
'bell':'<path d="M4 11.2V7.2a4 4 0 0 1 8 0v4l1.2 1.4H2.8zM6.5 14.3h3"/>',
'down':'<path d="M4 6.2l4 4 4-4"/>','up':'<path d="M4 9.8l4-4 4 4"/>','right':'<path d="M6.2 4l4 4-4 4"/>',
'plus':'<path d="M8 3v10M3 8h10"/>',
'scale':'<path d="M8 2.2v11.6M5.6 4.6L8 2.2l2.4 2.4M5.6 11.4L8 13.8l2.4-2.4M3 8h2M11 8h2"/>',
'ict':'<circle cx="8" cy="8" r="5.5"/><circle cx="8" cy="8" r="2.5"/><path d="M8 1v2.2M8 12.8V15M1 8h2.2M12.8 8H15"/>',
'zones':'<rect x="2" y="3" width="12" height="4" rx="1"/><rect x="2" y="9" width="12" height="4" rx="1" stroke-dasharray="2 1.6"/>',
'layers':'<path d="M8 2.3l6 3.1-6 3.1-6-3.1z"/><path d="M2 8.4l6 3.1 6-3.1M2 11.2l6 3.1 6-3.1"/>',
'replay':'<circle cx="8" cy="8" r="6"/><path d="M6.7 5.6l3.6 2.4-3.6 2.4z" fill="currentColor"/>',
'undo':'<path d="M5.2 3.8L2.6 6.4 5.2 9"/><path d="M2.6 6.4h7a3.6 3.6 0 0 1 0 7.2H7"/>',
'redo':'<path d="M10.8 3.8l2.6 2.6L10.8 9"/><path d="M13.4 6.4h-7a3.6 3.6 0 0 0 0 7.2H9"/>',
'expand':'<path d="M9.5 2.5h4v4M13.5 2.5L9.3 6.7M6.5 13.5h-4v-4M2.5 13.5l4.2-4.2"/>',
'cursor':'<path d="M4 2.6l8.6 5.1-3.9 1-1.8 3.9z" fill="currentColor" fill-opacity=".18"/>',
'trend':'<path d="M4.2 11.8l7.6-7.6"/><circle cx="3.3" cy="12.7" r="1.3"/><circle cx="12.7" cy="3.3" r="1.3"/>',
'hline':'<path d="M1.5 8h13"/><circle cx="8" cy="8" r="1.4" fill="currentColor"/>',
'ray':'<path d="M4.6 8h9.9"/><circle cx="3.2" cy="8" r="1.4"/><path d="M12.2 5.8L14.5 8l-2.3 2.2"/>',
'rect':'<rect x="2.5" y="4" width="11" height="8" rx="1"/><circle cx="2.5" cy="4" r="1" fill="currentColor"/><circle cx="13.5" cy="12" r="1" fill="currentColor"/>',
'fib':'<path d="M2.5 2v12M2.5 3h11M2.5 6.4h11M2.5 9.6h11M2.5 13h11" />',
'pos':'<rect x="2.5" y="2.5" width="11" height="5.2" rx="1" fill="#26A69A" fill-opacity=".35" stroke="#26A69A"/><rect x="2.5" y="8.3" width="11" height="5.2" rx="1" fill="#EF5350" fill-opacity=".35" stroke="#EF5350"/>',
'measure':'<path d="M2.4 10.6l8.2-8.2 3 3-8.2 8.2z"/><path d="M5 8l1.4 1.4M7 6l1.4 1.4M9 4l1.4 1.4"/>',
'text':'<path d="M3.5 3.5h9M8 3.5v9.5M6.3 13h3.4"/>',
'magnet':'<path d="M3.5 2.5v5.5a4.5 4.5 0 0 0 9 0V2.5"/><path d="M3.5 2.5h2.6v5.5a1.9 1.9 0 0 0 3.8 0V2.5h2.6"/><path d="M3.5 5h2.6M9.9 5h2.6"/>',
'eye':'<path d="M1.5 8S3.8 3.6 8 3.6 14.5 8 14.5 8 12.2 12.4 8 12.4 1.5 8 1.5 8z"/><circle cx="8" cy="8" r="2"/>',
'trash':'<path d="M2.8 4.3h10.4M6.2 4.3V2.8h3.6v1.5M4 4.3l.7 9.2h6.6l.7-9.2M6.7 6.8v4.4M9.3 6.8v4.4"/>',
'more':'<path d="M4 8h.01M8 8h.01M12 8h.01" stroke-width="2.4"/>',
'target':'<circle cx="8" cy="8" r="5.8"/><circle cx="8" cy="8" r="3"/><circle cx="8" cy="8" r=".8" fill="currentColor"/>',
'clock':'<circle cx="8" cy="8" r="5.8"/><path d="M8 4.8V8l2.3 1.5"/>',
'bolt':'<path d="M9 1.8L3.6 9h4l-1 5.2L12.4 7h-4z"/>',
'plan':'<rect x="3" y="2.8" width="10" height="11" rx="1.3"/><path d="M6 2v1.8h4V2M5.6 7.3l1.2 1.2 2.4-2.4M5.6 11h4.8"/>',
'pen':'<rect x="3" y="2" width="9.5" height="12" rx="1.3"/><path d="M5.5 5h4.5M5.5 7.8h2.5M9 12.5l.4-1.7 3.4-3.4 1.3 1.3-3.4 3.4z"/>',
'inbox':'<path d="M2 9.5l1.8-6h8.4l1.8 6v4H2zM2 9.5h3.6l.9 1.8h3l.9-1.8H14"/>',
'arrowdn':'<path d="M8 3v10M4.5 9.5L8 13l3.5-3.5"/>','arrowup':'<path d="M8 13V3M4.5 6.5L8 3l3.5 3.5"/>',
'star':'<path d="M8 2.2l1.8 3.7 4 .6-2.9 2.8.7 4L8 11.4l-3.6 1.9.7-4L2.2 6.5l4-.6z"/>',
'check':'<path d="M3.5 8.3l3 3 6-6.5"/>',
'news':'<rect x="2" y="3" width="12" height="10" rx="1.3"/><path d="M4.5 6h4M4.5 8.5h7M4.5 11h7"/>',
'list':'<path d="M5.5 4h8M5.5 8h8M5.5 12h8M2.5 4h.01M2.5 8h.01M2.5 12h.01"/>',
}
def ic(name,size='16',color='currentColor',sw='1.5'):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 16 16" fill="none" stroke="{color}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="flex:none;display:block">{IC[name]}</svg>')
def us():
    s=''.join(f'<rect y="{i*20/13:.2f}" width="20" height="{20/13:.2f}" fill="#B22234"/>' for i in range(0,13,2))
    dots=''.join(f'<circle cx="{x}" cy="{y}" r=".55" fill="#fff"/>' for y in (2,4.3,6.6,8.9) for x in ((1.8,4.4,7) if y in (2,6.6) else (3.1,5.7)))
    return f'<rect width="20" height="20" fill="#fff"/>{s}<rect width="9.5" height="10.8" fill="#3C3B6E"/>{dots}'
import math
FL={
'US':us(),
'EU':'<rect width="20" height="20" fill="#1F48B0"/>'+''.join(f'<circle cx="{10+5.6*math.cos(a*math.pi/6):.2f}" cy="{10+5.6*math.sin(a*math.pi/6):.2f}" r=".85" fill="#FFCC00"/>' for a in range(12)),
'GB':'<rect width="20" height="20" fill="#012169"/><path d="M0 0L20 20M20 0L0 20" stroke="#fff" stroke-width="4"/><path d="M0 0L20 20M20 0L0 20" stroke="#C8102E" stroke-width="1.4"/><path d="M10 0v20M0 10h20" stroke="#fff" stroke-width="6"/><path d="M10 0v20M0 10h20" stroke="#C8102E" stroke-width="3.4"/>',
'JP':'<rect width="20" height="20" fill="#F4F4F4"/><circle cx="10" cy="10" r="5" fill="#BC002D"/>',
'AU':'<rect width="20" height="20" fill="#C9962E"/><circle cx="10" cy="10" r="7.4" fill="none" stroke="#F4D27A" stroke-width="1.2"/><text x="10" y="13.3" text-anchor="middle" font-family="Inter,system-ui,sans-serif" font-size="8.6" font-weight="800" fill="#4A3409">Au</text>',
'OIL':'<rect width="20" height="20" fill="#2B2114"/><path d="M10 3.6c2.6 3.6 4.2 5.8 4.2 7.9a4.2 4.2 0 0 1-8.4 0c0-2.1 1.6-4.3 4.2-7.9z" fill="#F0A93B"/><path d="M8.4 11.6a1.8 1.8 0 0 0 1.6 1.8" stroke="#2B2114" stroke-width="1.1" fill="none" stroke-linecap="round"/>',
}
def flag(code,px):
    return (f'<span style="width:{px}px;height:{px}px;border-radius:50%;overflow:hidden;display:block;flex:none;box-shadow:inset 0 0 0 1px rgba(255,255,255,.08)">'
            f'<svg width="{px}" height="{px}" viewBox="0 0 20 20" aria-hidden="true" style="display:block">{FL[code]}</svg></span>')
ASSET={'US500':('US',),'US100':('US',),'US30':('US',),'XAUUSD':('AU',),'USOIL':('OIL',),
       'EURUSD':('EU','US'),'GBPUSD':('GB','US'),'USDJPY':('US','JP')}
IDX={'US500':'500','US100':'100','US30':'30'}
def asset(sym,px=20,ring='#0D1118'):
    parts=ASSET[sym]; w=px+4
    if len(parts)==1:
        badge=''
        if sym in IDX:
            badge=(f'<span style="position:absolute;right:-3px;bottom:-3px;min-width:{round(px*.62)}px;height:{round(px*.5)}px;padding:0 2px;box-sizing:border-box;border-radius:4px;'
                   f'background:#1E2A44;color:#CFE0FF;font:700 {max(7,round(px*.32))}px/{round(px*.5)}px Inter,system-ui,sans-serif;text-align:center;box-shadow:0 0 0 1.5px {ring}">{IDX[sym]}</span>')
        return f'<span aria-hidden="true" style="position:relative;width:{w}px;height:{px}px;display:block;flex:none"><span style="position:absolute;left:0;top:0">{flag(parts[0],px)}</span>{badge}</span>'
    small=round(px*.68)
    return (f'<span aria-hidden="true" style="position:relative;width:{w}px;height:{px}px;display:block;flex:none">'
            f'<span style="position:absolute;left:0;top:0">{flag(parts[0],round(px*.86))}</span>'
            f'<span style="position:absolute;right:0;bottom:-1px;border-radius:50%;box-shadow:0 0 0 1.5px {ring}">{flag(parts[1],small)}</span></span>')
src=open(sys.argv[1]).read()
def rep(m):
    kind,args=m.group(1),m.group(2).split('|')
    return ic(*args) if kind=='ic' else asset(args[0],int(args[1]) if len(args)>1 else 20,*(args[2:3]))
out=re.sub(r'\[\[(ic|as):([^\]]+)\]\]',rep,src)
assert not re.search(r'\[\[(ic|as):',out)
open(sys.argv[2],'w').write(out)
print(len(out))

BG='#090E14'; LIGHT='#FFFFFF'
def rgb(h): h=h.lstrip('#'); h=''.join(c*2 for c in h) if len(h)==3 else h; return tuple(int(h[i:i+2],16) for i in (0,2,4))
def comp(fg,a,bg): f,b=rgb(fg),rgb(bg); return '#%02X%02X%02X'%tuple(round(f[i]*a+b[i]*(1-a)) for i in range(3))
def L(h):
    c=[x/255 for x in rgb(h)];c=[x/12.92 if x<=.03928 else ((x+.055)/1.055)**2.4 for x in c];return .2126*c[0]+.7152*c[1]+.0722*c[2]
def cr(a,b): x,y=sorted([L(a),L(b)],reverse=True);return (x+.05)/(y+.05)
rows=[ # (group,item,used as,colour,alpha,kind) kind: line(3:1) text(4.5:1) fill(visible: >=1.2 vs bg as area)
('ICT','Midnight lines (dashed 1 3)','line','#787b86',1,'line'),
('ICT','Day-of-week labels (12 px)','text','#787b86',1,'text'),
('ICT','Opening-price lines (dotted 1 3)','line','#787b86',1,'line'),
('ICT','Opening-price labels (12 px)','text','#787b86',1,'text'),
('ICT','SD lines','line','#787b86',1,'line'),
('ICT','Session highlight fill','fill','#787b86',.10,'fill'),
('ICT','Opening-time verticals (London/NY/Europe)','line','#008080',.40,'line'),
('ICT','CBDR/ASIA/FLOUT box fill','fill','#787b86',.10,'fill'),
('ICT','CBDR/ASIA/FLOUT box outline','line','#787b86',.10,'line'),
('ICT','Box watermark label','text','#808080',.20,'wm'),
('ICT','Range table good / bad (text)','text','#1cac78',1,'text'),
('ICT','Range table bad (text)','text','#ff4040',1,'text'),
('Zones','Long zones 62–79% fill','fill','#089981',.10,'fill'),
('Zones','Short zones 62–79% fill','fill','#f23645',.10,'fill'),
('Zones','Zone labels long (11 px)','text','#089981',1,'text'),
('Zones','Zone labels short (11 px)','text','#f23645',1,'text'),
('Zones','Level lines blue (Asia ± pips)','line','#2962ff',.9,'line'),
('Zones','Level labels blue (11 px)','text','#2962ff',1,'text'),
('Zones','Level lines orange','line','#ff9800',.9,'line'),
('Zones','Time bands fill (protraction, window)','fill','#2962ff',.05,'fill'),
('Zones','Time band labels (11 px)','text','#2962ff',1,'text'),
('Zones','Picked zone band','fill','#2962ff',.10,'fill'),
('Positions','Target fill','fill','#089981',.2,'fill'),
('Positions','Stop fill','fill','#f23645',.2,'fill'),
('Positions','Entry line','line','#787b86',1,'line'),
('Drawings palette','Blue','line','#2962ff',1,'line'),
('Drawings palette','Red','line','#f23645',1,'line'),
('Drawings palette','Green','line','#089981',1,'line'),
('Drawings palette','Orange','line','#ff9800',1,'line'),
('Drawings palette','Purple','line','#9c27b0',1,'line'),
('Drawings palette','Cyan','line','#00bcd4',1,'line'),
('Drawings palette','Grey (also trend default)','line','#787b86',1,'line'),
('Drawings palette','Near-black','line','#131722',1,'line'),
('Candles','Up','fill','#089981',1,'solid'),
('Candles','Down','fill','#f23645',1,'solid'),
]
import json;out=[]
for g,i,u,c,a,k in rows:
    eff=comp(c,a,BG); r=cr(eff,BG); need={'line':3,'text':4.5,'fill':1.15,'wm':1.15,'solid':3}[k]
    out.append((g,i,c,a,eff,round(r,2),need,r>=need))
for o in out: print(f'{o[0]:16s}|{o[1]:42s}|{o[2]} a={o[3]}|eff {o[4]}|{o[5]:5.2f}:1 need {o[6]}|{"OK" if o[7] else "LOW"}')
json.dump(out,open('/tmp/t/aud/contrast.json','w'))

print('\n--- match today\'s visibility on the white chart ---')
WH='#FFFFFF'
def alpha_for(fg,target,bg=BG):
    best=None
    for k in range(1,101):
        a=k/100
        if cr(comp(fg,a,bg),bg)>=target: return a
    return 1
lows=[('ICT session fill','#787b86',.10),('ICT box fill','#787b86',.10),('ICT box outline','#787b86',.10),('ICT opening-time verticals','#008080',.40),
      ('Zones long fill','#089981',.10),('Zones short fill','#f23645',.10),('Zones time bands','#2962ff',.05),('Zones picked band','#2962ff',.10)]
for n,c,a in lows:
    t=cr(comp(c,a,WH),WH); na=alpha_for(c,t)
    print(f'{n:28s} today on white {t:.2f}:1  -> dark needs alpha {na:.2f} (now {a}) -> {cr(comp(c,na,BG),BG):.2f}:1')
# lighter teal alternative for verticals
for alt in ['#1A9E9E','#26A69A']:
    for a in (.4,.5,.6): print('teal alt',alt,a,round(cr(comp(alt,a,BG),BG),2))
for alt in ['#4F7CFF','#5B8CFF','#6E98FF']: print('blue label alt',alt,round(cr(alt,BG),2))
print('ink #D1D4DC',round(cr('#D1D4DC',BG),2),' text.1 #E8EAEE',round(cr('#E8EAEE',BG),2))

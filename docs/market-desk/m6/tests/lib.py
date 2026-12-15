"""M6 test helpers (browser test, test data). Shared by matrix.py and seq.py."""
import asyncio,json,sys,os,time
sys.path.insert(0,os.path.dirname(__file__))
from e2elib import SPECIAL,GRAB,check
from playwright.async_api import async_playwright
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
OUT="<work>/harness/out/m6"
URL="http://127.0.0.1:8765/"
W,H=1440,928   # 28 px Mac drag strip + 1440x900 app area (as M5)
JOURNAL="<work>/fh/SFP Journal/local-journal/journal-data.json"
# expected plot (spec 7 / F0 5a), keyed (L,R,B) 1 = collapsed
EXP={(0,0,0):(796,554),(0,0,1):(796,708),(0,1,0):(1046,554),(0,1,1):(1046,708),(1,0,0):(952,554),(1,0,1):(952,708),(1,1,0):(1202,554),(1,1,1):(1202,708)}
BOARD={(0,0,0):"Desk-1440",(0,0,1):"Desk-1440-collapsed",(0,1,0):"Desk-1440-right",(0,1,1):"Desk-1440-both",(1,0,0):"U11-left",(1,0,1):"U11-left-bottom",(1,1,0):"U11-left-right",(1,1,1):"U11-all"}
SEL={"L":'[data-act="exl"]',"R":'.exside [data-act="exside"]',"B":'[data-act="exb"]'}
async def launch(pw,init=None):
    br=await pw.chromium.launch(executable_path=CHROME);ctx=await br.new_context(viewport={"width":W,"height":H});pg=await ctx.new_page()
    errs=[];pg.on("pageerror",lambda e:errs.append(str(e)[:200]))
    await pg.add_init_script("if(!sessionStorage.getItem('m6i')){sessionStorage.setItem('m6i','1');localStorage.setItem('sfpView','exec');localStorage.setItem('sfpExSym','US500');localStorage.setItem('sfpExTf','m15');"+(init or "")+"}")
    return br,pg,errs
async def goto(pg):
    await pg.goto(URL);await pg.wait_for_function("window.__T&&__T.EX&&__T.EX.chart&&__T.EX.bars.length>0",timeout=30000);await pg.wait_for_timeout(1500)
async def seed(pg):
    """inject the 4 e2e drawings per symbol into the TEST journal (same as e2e.py), then reload"""
    for sym in ["US500","EURUSD"]:
        await pg.select_option("[data-exsel]",sym);await pg.wait_for_timeout(2500)
        P=await pg.evaluate("__T.EX.bars[__T.EX.bars.length-1].close")
        for did,d in SPECIAL(sym,P):
            o=dict(d,sym=sym,text="",color="#9c27b0")
            await pg.evaluate("(async([id,o])=>{await fetch('/api/set',{method:'POST',headers:{'Content-Type':'application/json','X-SFP':'1'},body:JSON.stringify({path:'drawings/'+id+'_'+o.sym,data:o})})})(%s)"%json.dumps([did,o]))
    await pg.reload();await pg.wait_for_function("window.__T&&__T.EX&&__T.EX.chart",timeout=30000);await pg.wait_for_timeout(2500)
def stored():
    d=json.load(open(JOURNAL));return json.dumps({k:d[k] for k in sorted(d) if k.startswith("drawings/") or k.startswith("positions/")},sort_keys=True)
async def settle(pg,ms=600):
    await pg.wait_for_timeout(ms)
    await pg.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
STATE_JS="""(()=>{const S=__T.S;const w=document.querySelector('.exw2');return {L:!!S.exL,R:!S.exSide,B:!!S.exB,cls:w?w.className:null,shellexl:document.getElementById('shell').classList.contains('exl'),
 ls:[localStorage.getItem('sfpExL'),localStorage.getItem('sfpExSide'),localStorage.getItem('sfpExB')]}})()"""
async def flags(pg):
    s=await pg.evaluate(STATE_JS);return (int(s["L"]),int(s["R"]),int(s["B"])),s
PLOT_JS="(()=>{const p=__T.EX.chart.paneSize();return [p.width,p.height]})()"
async def plot(pg):return await pg.evaluate(PLOT_JS)
def t1(pl,code):
    e=EXP[code];return abs(pl[0]-e[0])<=4 and abs(pl[1]-e[1])<=4
T5JS=r"""(()=>{const R=e=>{const r=e.getBoundingClientRect();return {x:r.left,y:r.top,w:r.width,h:r.height,r:r.right,b:r.bottom}};
 const q=s=>document.querySelector(s);
 const parts={topbar:q('.mdtop'),left:q('.side'),toolbar:q('.extb'),rail:q('.exrail'),chart:q('.exbox'),right:q('.exside'),bottom:q('.exbp')};
 const box={};for(const[k,e]of Object.entries(parts))if(e)box[k]=R(e);
 const keys=Object.keys(box),ov=[];
 for(let i=0;i<keys.length;i++)for(let j=i+1;j<keys.length;j++){const a=box[keys[i]],b=box[keys[j]];const ix=Math.min(a.r,b.r)-Math.max(a.x,b.x),iy=Math.min(a.b,b.b)-Math.max(a.y,b.y);if(ix>0.5&&iy>0.5)ov.push(keys[i]+'x'+keys[j])}
 const off=keys.filter(k=>{const a=box[k];return a.x<-0.5||a.y<-0.5||a.r>innerWidth+0.5||a.b>innerHeight+0.5});
 const clip=[];for(const k of ['left','bottom','rail']){const e=parts[k];if(e&&e.scrollHeight>e.clientHeight+1)clip.push(k+' +'+(e.scrollHeight-e.clientHeight))}
 const sc=parts.right&&parts.right.scrollHeight>parts.right.clientHeight+1?('right scrolls +'+(parts.right.scrollHeight-parts.right.clientHeight)):null;
 const tov=[];const grp=[parts.toolbar,...parts.toolbar.querySelectorAll('[role=group]')];
 for(const g of grp){const ch=[...g.children].filter(e=>e.offsetParent!==null&&getComputedStyle(e).position!=='absolute');for(let i=0;i<ch.length;i++)for(let j=i+1;j<ch.length;j++){const a=R(ch[i]),b=R(ch[j]);if(Math.min(a.r,b.r)-Math.max(a.x,b.x)>0.5&&Math.min(a.b,b.b)-Math.max(a.y,b.y)>0.5)tov.push((ch[i].className||ch[i].tagName)+'x'+(ch[j].className||ch[j].tagName))}}
 const tb=[...parts.toolbar.querySelectorAll('button,select,label')].filter(e=>e.offsetParent!==null);
 const tbOut=tb.filter(e=>{const a=R(e);return a.r>box.toolbar.r+0.5||a.x<box.toolbar.x-0.5||a.b>box.toolbar.b+0.5||a.y<box.toolbar.y-0.5}).length;
 const ex=__T.EX,ps=ex.chart.priceScale('right').width(),pn=ex.chart.paneSize(),ec=R(q('.exch'));
 // T2 geometry: the chart canvas fills the card; plot+scale = card width; nothing drawn under the rail
 const fill=Math.abs((pn.width+ps)-ec.w)<=1.5&&Math.abs((pn.height+ex.chart.timeScale().height())-ec.h)<=1.5;
 const underRail=ec.x<box.rail.r-0.5;
 const r=ex.chart.timeScale().getVisibleLogicalRange(),bs=ex.chart.timeScale().options().barSpacing;
 return {ov,off,clip,scroll:sc,tov,tbOut,fill,underRail,plot:[pn.width,pn.height],ps,range:r?[r.from,r.to]:null,nbars:ex.bars.length,bs,lastVisible:r?r.to>=ex.bars.length-1&&r.from<=ex.bars.length-1:false,
  boxes:Object.fromEntries(Object.entries(box).map(([k,v])=>[k,[v.x,v.y-q('.mdtop').getBoundingClientRect().top,v.w,v.h].map(z=>+z.toFixed(1))]))}})()"""
async def t5(pg):return await pg.evaluate(T5JS)
def t5ok(r):return not r["ov"] and not r["off"] and not r["clip"] and not r["tov"] and r["tbOut"]==0 and r["fill"] and not r["underRail"]
FIT="""(()=>{const H=__T.DRW.hosts.ex,G=__T.E.drwGeo(H);if(!G)return;const ts=Object.values(__T.DK.drw).filter(d=>d.sym===__T.EX.sym).flatMap(d=>[d.t1,d.t2].filter(Boolean));const L=ts.map(t=>__T.E.drwL(G,t));const a=Math.min(...L),z=Math.max(...L),m=Math.max(4,(z-a)*0.15);__T.EX.chart.timeScale().setVisibleLogicalRange({from:a-m,to:z+m})})()"""
async def t3(pg,fit=False):
    if fit:
        await pg.evaluate(FIT);await pg.wait_for_timeout(400)
    tf=await pg.evaluate("__T.EX.tf");g=await pg.evaluate(GRAB);return check(g,tf)   # (worst px, where, count)
def t3ok(r):return r[0]!="no chart" and r[0]==0 and r[2]>0
async def toggle(pg,which):
    await pg.click(SEL[which]);await settle(pg,500)
async def goto_state(pg,code):
    cur,_=await flags(pg)
    for i,k in enumerate("LRB"):
        if cur[i]!=code[i]:await toggle(pg,k)

SELPT="""(()=>{const E=__T.EX;const d=Object.values(__T.DK.drw).find(d=>d.sym===E.sym&&d.type==='trend');if(!d)return null;const e=document.querySelector('[data-did="'+d.id+'"].hit');if(!e)return null;const sv=e.ownerSVGElement.getBoundingClientRect();const n=a=>+e.getAttribute(a);return [sv.left+(n('x1')+n('x2'))/2,sv.top+(n('y1')+n('y2'))/2,d.id]})()"""
T6JS=r"""(()=>{const R=e=>{const r=e.getBoundingClientRect();return {x:r.left,y:r.top,r:r.right,b:r.bottom}};const q=s=>document.querySelector(s);const bar=q('.exbox .drwbar');if(!bar||bar.offsetParent===null)return {bar:false};
 const b=R(bar),card=R(q('.exbox')),lg=q('.exlg'),ps=__T.EX.chart.priceScale('right').width(),ch=R(q('.exch'));const I=(a,c)=>Math.min(a.r,c.r)-Math.max(a.x,c.x)>0.5&&Math.min(a.b,c.b)-Math.max(a.y,c.y)>0.5;
 const o={bar:true,inCard:b.x>=card.x-0.5&&b.r<=card.r+0.5&&b.y>=card.y-0.5&&b.b<=card.b+0.5,legend:lg&&lg.offsetParent!==null?I(b,R(lg)):false,scale:b.r>ch.r-ps+0.5,panels:[]};
 for(const [k,s] of [['left','.side'],['right','.exside'],['bottom','.exbp'],['toolbar','.extb'],['rail','.exrail']]){const e=q(s);if(e&&I(b,R(e)))o.panels.push(k)}
 o.rect=[b.x,b.y,b.r,b.b].map(z=>+z.toFixed(1));o.legendRect=lg?(r=>[r.x,r.y,r.r,r.b].map(z=>+z.toFixed(1)))(R(lg)):null;return o})()"""
async def t6(pg):
    p=await pg.evaluate(SELPT)
    if not p:return {"bar":False,"why":"no drawing point"}
    await pg.mouse.click(p[0],p[1]);await pg.wait_for_timeout(500)
    o=await pg.evaluate(T6JS);o["did"]=p[2];return o
def t6ok(o):return o.get("bar") and o["inCard"] and not o["legend"] and not o["scale"] and not o["panels"]

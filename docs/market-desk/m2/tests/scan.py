"""M2 check C: text >= 4.5:1 (large text >= 3:1), lines/icons >= 3:1, and light surfaces left behind (expect 0), on all 9 tabs at 1440x900.
Effective colour = element colour with its own and ancestors' opacity, composited over the stacked backgrounds. Chart canvases are not readable
(Lightweight Charts draws on canvas): their colours are covered by the U5 audit test + the LWC option check. usage: scan.py <tag>"""
import asyncio,json,sys
from playwright.async_api import async_playwright
TAG=sys.argv[1]; OUT="<work>/harness/out/m2"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
VIEWS=[('Week','plan'),('Charts','charts'),('Calendar','cal'),('Studies','study'),('Chart','exec'),('Chart desk','desk'),('Journal','week'),('Review','review'),('Insights','insights')]
JS=r"""(()=>{
const num=s=>{if(!s)return null;if(s==='transparent')return[0,0,0,0];const m=s.match(/-?[\d.]+(?:e-?\d+)?%?/g);if(!m)return null;
  if(s.startsWith('color(')){const v=m.slice(0,3).map(x=>+x*255);const a=m.length>3?(String(m[3]).endsWith('%')?parseFloat(m[3])/100:+m[3]):1;return[...v,a]}
  const v=m.slice(0,3).map(Number),a=m.length>3?+m[3]:1;return[...v,a]};
const over=(f,b)=>{const a=f[3];return[f[0]*a+b[0]*(1-a),f[1]*a+b[1]*(1-a),f[2]*a+b[2]*(1-a),1]};
const L=c=>{const q=c.slice(0,3).map(v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)});return .2126*q[0]+.7152*q[1]+.0722*q[2]};
const CR=(a,b)=>{const x=L(a),y=L(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
const PAGE=num(getComputedStyle(document.documentElement).getPropertyValue('--page').trim()?getComputedStyle(document.body).backgroundColor:'rgb(5,9,14)')||[5,9,14,1];
function bgOf(el){const st=[];let img=false;for(let e=el;e&&e.nodeType===1;e=e.parentElement){const cs=getComputedStyle(e);if(cs.backgroundImage&&cs.backgroundImage!=='none'&&!/mask/.test(cs.backgroundImage))img=true;const c=num(cs.backgroundColor);if(c&&c[3]>0){st.push(c);if(c[3]>=1)break}}
  let b=[5,9,14,1];for(let i=st.length-1;i>=0;i--)b=over(st[i],b);return{b,img}}
function opac(el){let o=1;for(let e=el;e&&e.nodeType===1;e=e.parentElement){const v=+getComputedStyle(e).opacity;if(!isNaN(v))o*=v}return o}
function vis(el){const r=el.getBoundingClientRect();if(r.width<1||r.height<1)return false;for(let e=el;e&&e.nodeType===1;e=e.parentElement){const cs=getComputedStyle(e);if(cs.display==='none'||cs.visibility==='hidden')return false}return true}
function path(el){let p=el.tagName.toLowerCase();if(el.id)p+='#'+el.id;const c=(el.getAttribute&&el.getAttribute('class')||'').trim().split(/\s+/).filter(Boolean).slice(0,2).join('.');if(c)p+='.'+c;const par=el.parentElement;if(par){const c2=(par.getAttribute('class')||'').trim().split(/\s+/).filter(Boolean)[0];p=par.tagName.toLowerCase()+(c2?'.'+c2:'')+'>'+p}return p}
const fails=[],lines=[],dec=[];let nText=0,nLine=0;
for(const el of document.querySelectorAll('body *')){
  if(['SCRIPT','STYLE','CANVAS'].includes(el.tagName))continue;
  const own=[...el.childNodes].filter(n=>n.nodeType===3&&n.textContent.trim().length>0).map(n=>n.textContent.trim()).join(' ');
  const isSvg=el instanceof SVGElement;
  if(own&&vis(el)&&!el.closest('[hidden]')){
    const cs=getComputedStyle(el);let col=num(isSvg?cs.fill:cs.color);if(!col)continue;
    const fo=isSvg?+cs.fillOpacity:1;col[3]*=fo*opac(el);const {b,img}=bgOf(isSvg?(el.closest('svg').parentElement||el):el);
    let b2=b;if(isSvg){const pv=el.previousElementSibling;if(pv&&pv.tagName.toLowerCase()==='rect'){const pc=getComputedStyle(pv),pf=num(pc.fill);if(pf&&pf[3]>0){pf[3]*=(+pc.fillOpacity)*opac(pv);if(pf[3]>0.5)b2=over(pf,b)}}}
    if(img)continue;const f=over(col,b2);const r=CR(f,b2);const fs=parseFloat(cs.fontSize),bold=+cs.fontWeight>=700;const large=fs>=24||(fs>=18.66&&bold);
    nText++;const icon=!!el.closest('[aria-hidden="true"]');const need=icon?3:(large?3:4.5);
    if(r<need-1e-9){const rec={p:path(el),t:own.slice(0,30),fs,r:+r.toFixed(2),need,fg:f.slice(0,3).map(Math.round).join(','),bg:b2.slice(0,3).map(Math.round).join(',')};
      (isSvg&&/rgba?\(128, 128, 128, 0?\.2\)/.test(cs.fill)?dec:fails).push(rec)}
  }
  // lines/icons: svg shapes with a stroke (or a filled icon glyph), skip hit areas and transparent strokes
  if(isSvg&&['line','path','polyline','circle','rect','polygon','ellipse'].includes(el.tagName.toLowerCase())&&vis(el)&&!el.classList.contains('hit')&&!el.classList.contains('ns')&&!el.classList.contains('cap')){
    const cs=getComputedStyle(el);const st=num(cs.stroke==='none'?'':cs.stroke);const sw=parseFloat(cs.strokeWidth)||0;
    if(!st||sw<=0)continue;const svg=el.closest('svg');const big=svg.getBoundingClientRect().width>60;
    st[3]*=(+cs.strokeOpacity)*opac(el);if(st[3]<=0.01)continue;const {b}=bgOf(svg.parentElement||svg);const f=over(st,b);const r=CR(f,b);nLine++;
    if(r<3-1e-9){const fl=num(cs.fill);if(fl&&fl[3]*opac(el)>0.5){const ff=over([fl[0],fl[1],fl[2],fl[3]*opac(el)],b);if(CR(ff,b)>=3)continue}const rec={p:path(el),r:+r.toFixed(2),stroke:cs.stroke,so:+(st[3]).toFixed(2),big,fill:cs.fill};
      // decorative by decision: ICT box outline (rect with fill and stroke the same rgba .12)
      (el.tagName==='rect'&&cs.fill===cs.stroke?dec:lines).push(rec)}
  }
}
const light=[...document.querySelectorAll('body *')].filter(e=>{const r=e.getBoundingClientRect();if(r.width<40||r.height<20)return false;if(!vis(e))return false;const c=num(getComputedStyle(e).backgroundColor);if(!c)return false;return c[3]>0.5&&(c[0]+c[1]+c[2])/3>200}).map(e=>path(e));
return{nText,nLine,fails:fails.slice(0,60),nFails:fails.length,lines:lines.slice(0,40),nLines:lines.length,decorative:dec.slice(0,8),light}})()"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME);res={};tot=0
        for name,v in VIEWS:
            pg=await b.new_page(viewport={"width":1440,"height":900});errs=[];pg.on("pageerror",lambda e:errs.append(str(e)[:200]))
            ict=json.dumps(dict(fill=True,asia2=True,lop=True,eop=True,nyopp=True,eopp=True,aftpp=True,wo=True,mo=True,cbdr=True,asia=True,flout=True,sd=True,sdn=2,tbl=True,dow=True))
            await pg.add_init_script(f"localStorage.setItem('sfpView','{v}');localStorage.setItem('sfpExSym','US500');localStorage.setItem('sfpExTf','m15');localStorage.setItem('sfpIct',{json.dumps(ict)})")
            await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(6500)
            if v=='desk':
                try:await pg.click('[data-act="dkpd"]',timeout=1500);await pg.wait_for_timeout(500)
                except Exception:pass
            r=await pg.evaluate(JS);r['errors']=errs;res[name]=r;tot+=r['nFails']+r['nLines']+len(r['light'])
            print(name,'text',r['nText'],'fail',r['nFails'],'| line/icon',r['nLine'],'fail',r['nLines'],'| light surfaces',len(r['light']),'| decorative',len(r['decorative']),'| errors',len(errs))
            for f in r['fails'][:12]:print('   T',f)
            for f in r['lines'][:8]:print('   L',f)
            for f in r['light'][:5]:print('   S',f)
            await pg.close()
        json.dump(res,open(f"{OUT}/scan_{TAG}.json","w"),indent=1);print('TOTAL problems',tot);await b.close()
asyncio.run(main())

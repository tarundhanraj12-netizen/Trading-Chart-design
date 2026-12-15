import asyncio,json
from playwright.async_api import async_playwright
STATES=[('000','Desk-1440'),('001','Desk-1440-collapsed'),('010','Desk-1440-right'),('011','Desk-1440-both'),('100','U11-left'),('101','U11-left-bottom'),('110','U11-left-right'),('111','U11-all')]
JS=r"""(()=>{
 const R=e=>{const r=e.getBoundingClientRect();return {x:r.left,y:r.top,w:r.width,h:r.height,r:r.right,b:r.bottom}};
 const q=s=>document.querySelector(s);
 const parts={topbar:q('header'),left:q('aside[aria-label^="Markets and workflow"]'),toolbar:q('div[role=toolbar]'),rail:q('nav[aria-label="Drawing tools"]'),
   chart:q('section[aria-label^="US500"]'),bottom:q('section[aria-label="Positions and trades"]'),right:q('aside[aria-label^="Context"]'),focus:q('section[aria-label="Today\'s Focus"]')};
 const box={};for(const[k,e]of Object.entries(parts))if(e)box[k]=R(e);
 const ch=box.chart;const ax=Math.round(66),ta=28;box.priceScale={x:ch.r-1-ax,y:ch.y,w:ax,h:ch.h,r:ch.r-1,b:ch.b};box.plot={x:ch.x+1,y:ch.y+1,w:ch.w-2-ax,h:ch.h-2-ta};
 const keys=['topbar','left','toolbar','rail','chart','bottom','right','focus'].filter(k=>box[k]);const ov=[];
 for(let i=0;i<keys.length;i++)for(let j=i+1;j<keys.length;j++){const a=box[keys[i]],b=box[keys[j]];const ix=Math.min(a.r,b.r)-Math.max(a.x,b.x),iy=Math.min(a.b,b.b)-Math.max(a.y,b.y);if(ix>0.5&&iy>0.5)ov.push(keys[i]+'×'+keys[j])}
 const out=keys.filter(k=>{const a=box[k];return a.x<-0.5||a.y<-0.5||a.r>innerWidth+0.5||a.b>innerHeight+0.5});
 // clipping: any panel whose content overflows
 const clip=[];for(const k of ['left','right','bottom','focus','rail']){const e=parts[k];if(e&&e.scrollHeight>e.clientHeight+1)clip.push(k+' +'+(e.scrollHeight-e.clientHeight)+'px')}
 // toolbar children inside toolbar and not overlapping each other
 const tb=[...parts.toolbar.querySelectorAll(':scope > *, :scope > div > *')].filter(e=>e.tagName==='BUTTON'||e.getAttribute('role')==='group');
 const tov=[];for(let i=0;i<tb.length;i++)for(let j=i+1;j<tb.length;j++){const a=R(tb[i]),b=R(tb[j]);if(Math.min(a.r,b.r)-Math.max(a.x,b.x)>0.5&&Math.min(a.b,b.b)-Math.max(a.y,b.y)>0.5)tov.push(i+'×'+j)}
 const tbOut=tb.filter(e=>{const a=R(e);return a.r>box.toolbar.r+0.5}).length;
 return {plot:[Math.round(box.plot.w),Math.round(box.plot.h)],overlaps:ov,offscreen:out,clipped:clip,toolbarOverlaps:tov,toolbarOutside:tbOut,
   gaps:{railToChart:Math.round(box.chart.x-box.rail.r),chartToRight:box.right?Math.round(box.right.x-box.chart.r):null,chartToBottom:box.bottom?Math.round(box.bottom.y-box.chart.b):null}};
})()"""
STRIP=r"""(()=>{
 const st=document.querySelector('aside[aria-label="Markets and workflow (collapsed)"]');if(!st)return null;
 const sr=st.getBoundingClientRect();const items=[...st.querySelectorAll('button,a')];
 const rgb=s=>s.match(/\d+(\.\d+)?/g).map(Number);
 const L=c=>{const v=c.slice(0,3).map(x=>{x/=255;return x<=.03928?x/12.92:((x+.055)/1.055)**2.4});return .2126*v[0]+.7152*v[1]+.0722*v[2]};
 const CR=(a,b)=>{const x=L(a),y=L(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
 const bgOf=e=>{while(e){const c=getComputedStyle(e).backgroundColor;const v=rgb(c);if(v.length<4||v[3]>0)return v;e=e.parentElement}return [5,9,14]};
 const res=[];let minFont=99;
 for(const e of items){const r=e.getBoundingClientRect();const inside=r.top>=sr.top-0.5&&r.bottom<=sr.bottom+0.5&&r.left>=sr.left-0.5&&r.right<=sr.right+0.5;
   const texts=[...e.querySelectorAll('span')].filter(x=>x.children.length===0&&x.textContent.trim());
   const t=texts.map(x=>{const cs=getComputedStyle(x);const fsz=parseFloat(cs.fontSize);minFont=Math.min(minFont,fsz);return {text:x.textContent.trim(),font:fsz,contrast:+CR(rgb(cs.color),bgOf(x)).toFixed(2),overflow:x.scrollWidth>x.clientWidth+0.5||x.getBoundingClientRect().right>r.right+0.5}});
   res.push({label:e.getAttribute('aria-label'),title:!!e.getAttribute('title'),w:Math.round(r.width),h:Math.round(r.height),inside,texts:t,bg:bgOf(e).slice(0,3)})}
 return {strip:[Math.round(sr.width),Math.round(sr.height)],scrollOverflow:st.scrollHeight-st.clientHeight,spareBottom:Math.round(sr.bottom-Math.max(...items.map(e=>e.getBoundingClientRect().bottom))),minFont,items:res}
})()"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        out={}
        for code,n in STATES:
            pg=await b.new_page(viewport={"width":1440,"height":900})
            html=open(f'/home/claude/mdmock/project/{n}.dc.html').read().replace('<script src="./support.js"></script>','')
            await pg.route("**/*",lambda r: r.abort() if 'google' in r.request.url else r.continue_())
            await pg.set_content(html);await pg.wait_for_timeout(300)
            m=await pg.evaluate(JS);m['board']=n
            if code[0]=='1': m['strip']=await pg.evaluate(STRIP)
            out[code]=m;await pg.close()
        await b.close()
    json.dump(out,open('/tmp/t/fid/m6check.json','w'),indent=1)
    for c,m in out.items():
        print(c,m['board'].ljust(20),'plot',m['plot'],'overlaps',m['overlaps'] or 'none','offscreen',m['offscreen'] or 'none','clipped',m['clipped'] or 'none','toolbar ov/out',len(m['toolbarOverlaps']),m['toolbarOutside'],'gaps',m['gaps'])
asyncio.run(main())

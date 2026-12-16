"""compose.py <out.png> <label1> <img1> <x,y,w,h> <label2> <img2> <x,y,w,h> ... : stacks crops (board vs app) into one PNG (no PIL needed)."""
import asyncio,sys,base64
from playwright.async_api import async_playwright
a=sys.argv[1:];out=a[0];items=[a[i:i+3] for i in range(1,len(a),3)]
def b64(p):return base64.b64encode(open(p,'rb').read()).decode()
html='<body style="margin:0;background:#222;font:12px sans-serif;color:#fff">'
W=0
for lab,img,box in items:
    x,y,w,h=map(int,box.split(','));W=max(W,w)
    html+=f'<div style="padding:4px 8px">{lab}</div><div style="width:{w}px;height:{h}px;overflow:hidden;position:relative"><img src="data:image/png;base64,{b64(img)}" style="position:absolute;left:-{x}px;top:-{y}px"></div>'
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome");pg=await br.new_page(viewport={"width":W,"height":600})
        await pg.set_content(html);await pg.wait_for_timeout(500);await pg.screenshot(path=out,full_page=True);await br.close()
asyncio.run(main())

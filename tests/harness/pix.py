import asyncio,json
from playwright.async_api import async_playwright
import numpy as np, io
from PIL import Image
ov=json.load(open("/tmp/t/ov100.json"))
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]);pg=await b.new_page(viewport={"width":1440,"height":900})
        imgs={}
        for o in [1,.5,.2]:
            body=ov if o==1 else '<g opacity="%s">%s</g>'%(o,ov)
            await pg.set_content('<html><body style="margin:0;background:transparent"><svg width="1440" height="900" style="font:12px sans-serif">%s</svg></body></html>'%body)
            imgs[o]=np.array(Image.open(io.BytesIO(await pg.screenshot(omit_background=True))).convert("RGBA")).astype(float)
        a=imgs[1][...,3];m=a>8
        for o in [.5,.2]:
            ao=imgs[o][...,3];ratio=ao[m]/a[m]
            rgb=np.abs(imgs[o][...,:3][m]-imgs[1][...,:3][m]).mean()
            print(f"group {o}: painted px {m.sum()} | alpha ratio mean {ratio.mean():.3f} (sd {ratio.std():.3f}) | colour difference where painted {rgb:.2f}/255 | new painted px outside the original {(ao[~m]>8).sum()}")
        await b.close()
asyncio.run(main())

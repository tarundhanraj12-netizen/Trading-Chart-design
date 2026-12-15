"""left column shots after the background fill (22 s). usage: stripshot.py <tag>  -> out/m9/left_exp_<tag>.png, left_strip_<tag>.png"""
import asyncio,sys
from playwright.async_api import async_playwright
TAG=sys.argv[1];O="<work>/harness/out/m9/"
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome");pg=await br.new_page(viewport={"width":1440,"height":928})
        await pg.goto("http://127.0.0.1:8765/");await pg.evaluate("localStorage.setItem('sfpView','exec');localStorage.setItem('sfpExSym','US500');localStorage.setItem('sfpExTf','m15');localStorage.setItem('sfpExL','')");await pg.reload()
        await pg.wait_for_function("window.__T&&__T.EX&&__T.EX.chart&&__T.EX.bars.length>0",timeout=30000);await pg.wait_for_timeout(22000);await pg.mouse.move(700,500)
        await pg.screenshot(path=O+f"left_exp_{TAG}.png")
        await pg.click('[data-act="exl"]');await pg.wait_for_timeout(1500);await pg.mouse.move(700,500);await pg.screenshot(path=O+f"left_strip_{TAG}.png");await br.close()
asyncio.run(main())

import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome");pg=await br.new_page(viewport={"width":1440,"height":928})
        await pg.add_init_script("localStorage.setItem('sfpView','exec');localStorage.setItem('sfpExSym','US500');localStorage.setItem('sfpExTf','m15');localStorage.setItem('sfpExSide','1')")
        await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(7000)
        for k,sel in [("asset",'[data-act="exas"]'),("ict",'[data-act="exict"]'),("zones",'[data-act="exzn"]'),("scale",'[data-act="exsc"]'),("layers",'[data-act="exlay"]')]:
            await pg.click(sel);await pg.wait_for_timeout(500);await pg.mouse.move(2,2)
            await pg.screenshot(path=f"menu_{k}.png",clip={"x":200,"y":28,"width":1240,"height":420});await pg.keyboard.press("Escape");await pg.wait_for_timeout(300)
        await br.close()
asyncio.run(main())

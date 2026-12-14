import asyncio,shutil,json
from playwright.async_api import async_playwright
D="/tmp/fh/TradingCharts/data_live"
async def main():
    lb="/tmp/fh/TradingCharts/live/live_bars.json";shutil.copy(lb,"/tmp/t/lb.bak");j=json.load(open(lb))
    for k,v in j.items():
        if isinstance(v,dict):v.pop("m1",None)
    json.dump(j,open(lb,"w"))
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]);pg=await br.new_page(viewport={"width":1500,"height":950})
        errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.add_init_script("localStorage.setItem('sfpView','exec');localStorage.setItem('sfpExTf','m1')")
        await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(8000);await pg.select_option("[data-exsel]","EURUSD");await pg.wait_for_timeout(2500)
        g=lambda:pg.evaluate("(e=>e&&!e.hidden?e.innerText.replace(/\\n/g,' | '):'(none)')(document.querySelector('.exempty'))")
        print("1m with no 1-minute prices:",await g());await pg.screenshot(path="/tmp/t/s1/EMPTY 1m.png")
        await pg.click('[data-extf="m15"]');await pg.wait_for_timeout(1500);print("switch to 15m:",await g())
        shutil.move(f"{D}/NZDUSD_15m_ET.csv","/tmp/t/nz.bak");await pg.select_option("[data-exsel]","NZDUSD");await pg.wait_for_timeout(4000)
        print("asset with no price file:",await g(),"| corner:",repr(await pg.evaluate("document.querySelector('.excorner').innerText")));await pg.screenshot(path="/tmp/t/s1/EMPTY no prices.png")
        shutil.move("/tmp/t/nz.bak",f"{D}/NZDUSD_15m_ET.csv");await pg.click('[data-act="exrefresh"]');await pg.wait_for_timeout(5000);print("file back + refresh:",await g(),"| bars",await pg.evaluate("__T.EX.bars.length"))
        print("page errors:",errs[:3]);await br.close()
    shutil.move("/tmp/t/lb.bak",lb)
asyncio.run(main())

import asyncio,json,os,shutil,subprocess
from playwright.async_api import async_playwright
D="/tmp/fh/TradingCharts/data_live";LV="/tmp/fh/TradingCharts/live"
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]);pg=await br.new_page(viewport={"width":1500,"height":950})
        errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.add_init_script("localStorage.setItem('sfpView','exec');localStorage.setItem('sfpExTf','m15')")
        await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(8000);await pg.select_option("[data-exsel]","EURUSD");await pg.wait_for_timeout(2500)
        lg=lambda:pg.evaluate("document.querySelector('.exlg').innerText.replace(/\\n/g,' ')+' | toolbar: '+((document.getElementById('exLive')||{}).textContent||'')")
        print("1 feed running, legend:",(await lg())[-40:])
        await pg.wait_for_timeout(1000)
        print("2 feed stopped 20 s, legend:",(await lg())[-45:]);await pg.screenshot(path="/tmp/t/s1/ERR feed offline.png")
        open(LV+"/live.json","w").write('{"_utc": 17972, garbage');await pg.wait_for_timeout(4000)
        print("3 corrupt live.json: page errors so far",len(errs),"| chart bars",await pg.evaluate("__T.EX.bars.length"),"| legend:",(await lg())[-45:])
        shutil.move(f"{D}/NZDUSD_15m_ET.csv","/tmp/t/NZDUSD_15m_ET.csv.bak")
        await pg.select_option("[data-exsel]","NZDUSD");await pg.wait_for_timeout(4000)
        print("4 NZDUSD 15m file missing: note =",await pg.evaluate("(document.querySelector('.exnote')||{}).textContent"),"| bars",await pg.evaluate("__T.EX.bars.length"),"| legend:",(await lg())[:60]);await pg.screenshot(path="/tmp/t/s1/ERR missing file.png")
        shutil.move("/tmp/t/NZDUSD_15m_ET.csv.bak",f"{D}/NZDUSD_15m_ET.csv")
        await pg.click('[data-act="exrefresh"]');await pg.wait_for_timeout(5000)
        print("5 file back + Refresh: note =",await pg.evaluate("(document.querySelector('.exnote')||{}).textContent"),"| bars",await pg.evaluate("__T.EX.bars.length"))
        src=f"{D}/GBPUSD_15m_ET.csv";shutil.copy(src,"/tmp/t/GBP.bak")
        with open(src,"a") as f:f.write("not,a,row\n2026-12-14 09:45,abc,,,\n")
        await pg.select_option("[data-exsel]","GBPUSD");await pg.wait_for_timeout(4000)
        print("6 GBPUSD file with 2 junk rows: bars",await pg.evaluate("__T.EX.bars.length"),"| any NaN in candles:",await pg.evaluate("__T.EX.bars.some(b=>[b.open,b.high,b.low,b.close].some(v=>!isFinite(v)))"))
        shutil.move("/tmp/t/GBP.bak",src)
        print("page errors:",errs[:5]);await br.close()
asyncio.run(main())

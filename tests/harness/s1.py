import asyncio,json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]);pg=await b.new_page(viewport={"width":1500,"height":950})
        errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.add_init_script("localStorage.setItem('sfpView','exec');localStorage.removeItem('sfpExSide');localStorage.removeItem('sfpExLay')")
        await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(8000)
        R={}
        R["menu label"]=await pg.evaluate("[...document.querySelectorAll('nav button,aside button')].map(b=>b.innerText.trim()).filter(t=>/^Chart/.test(t))")
        R["sidebar closed by default"]=await pg.evaluate("!document.querySelector('.exside')")
        R["toolbar height"]=await pg.evaluate("document.querySelector('.extb').getBoundingClientRect().height")
        R["chart size closed"]=await pg.evaluate("(r=>[r.width,r.height])(document.querySelector('.exbox').getBoundingClientRect())")
        await pg.screenshot(path="/tmp/t/s1/1_default.png")
        # asset picker
        await pg.select_option("[data-exsel]","EURUSD");await pg.wait_for_timeout(2500)
        R["picker switches asset"]=await pg.evaluate("__T.EX.sym")
        # sidebar
        await pg.click('[data-act="exside"]');await pg.wait_for_timeout(1500)
        R["sidebar rule rows"]=await pg.evaluate("document.querySelectorAll('.exside .exrules .exr').length")
        R["rules same as exRules()"]=await pg.evaluate("(()=>{const F=__T.F,t=F.nyToday(),D=F.exData('EURUSD'),R=F.exRules('EURUSD',D,F.EC.news,t);const rows=[...document.querySelectorAll('.exside .exr')].map(r=>[...r.children].slice(1).map(c=>c.textContent).join('|'));return R.length===rows.length&&R.every((r,i)=>rows[i]===r[1]+'|'+r[2])})()")
        R["be active cells"]=await pg.evaluate("document.querySelectorAll('.exside .exba .bc').length")
        R["chart size with sidebar"]=await pg.evaluate("(r=>[r.width,r.height])(document.querySelector('.exbox').getBoundingClientRect())")
        await pg.screenshot(path="/tmp/t/s1/2_sidebar.png")
        # layers
        await pg.click('[data-act="exlay"]');await pg.wait_for_timeout(600)
        R["layer switches"]=await pg.evaluate("[...document.querySelectorAll('.exlayp .exlr')].map(x=>x.innerText.split('\\n')[0]+':'+x.getAttribute('aria-checked'))")
        await pg.click('[data-act="exset"]');await pg.wait_for_timeout(500)
        R["ICT settings boxes"]=await pg.evaluate("document.querySelectorAll('.exlayp .exset input').length")
        await pg.screenshot(path="/tmp/t/s1/3_layers.png")
        on=await pg.evaluate("document.querySelector('.exov').innerHTML.length")
        await pg.click('[data-exlay="ict"]');await pg.wait_for_timeout(800)
        off=await pg.evaluate("document.querySelector('.exov').innerHTML.length")
        await pg.click('[data-exlay="ict"]');await pg.wait_for_timeout(800)
        back=await pg.evaluate("document.querySelector('.exov').innerHTML.length")
        R["ICT layer overlay size on/off/on"]=[on,off,back]
        await pg.click('[data-exlay="zones"]');await pg.wait_for_timeout(800)
        z=await pg.evaluate("document.querySelector('.exov').innerHTML.length")
        await pg.click('[data-exlay="zones"]');await pg.wait_for_timeout(800)
        R["zones off overlay size"]=z
        await pg.click('[data-act="exwl"]');await pg.wait_for_timeout(1200)
        R["All zones listed in sidebar"]=(await pg.evaluate("document.querySelector('#exZones').innerText"))[:120].replace("\n"," / ")
        await pg.mouse.click(900,600);await pg.wait_for_timeout(500)
        R["layers closes on outside click"]=await pg.evaluate("!document.querySelector('.exlayp')")
        await pg.screenshot(path="/tmp/t/s1/4_allzones.png")
        await pg.click('[data-act="exwl"]') if await pg.locator('[data-act="exwl"]').count() else None
        # focus
        await pg.keyboard.press("f");await pg.wait_for_timeout(1200)
        R["focus chart size"]=await pg.evaluate("(r=>[r.width,r.height])(document.querySelector('.exbox').getBoundingClientRect())")
        R["focus hides corner/legend/rail"]=await pg.evaluate("['.excorner','.exlg','.exrail','.extb','.exside'].map(s=>{const e=document.querySelector(s);return !e||getComputedStyle(e).display==='none'})")
        await pg.screenshot(path="/tmp/t/s1/5_focus.png")
        await pg.keyboard.press("Escape");await pg.wait_for_timeout(800)
        R["Esc leaves focus"]=await pg.evaluate("!document.querySelector('.exw2.focus')")
        await pg.keyboard.press("]");await pg.wait_for_timeout(800)
        R["] toggles sidebar"]=await pg.evaluate("!document.querySelector('.exside')")
        # replay + tf still work
        await pg.click('[data-extf="h1"]') if await pg.locator('[data-extf="h1"]').count() else None;await pg.wait_for_timeout(1500)
        R["TF"]=await pg.evaluate("__T.EX.tf")
        await pg.reload();await pg.wait_for_timeout(7000)
        R["sidebar remembered closed after reload"]=await pg.evaluate("!document.querySelector('.exside')")
        R["errors"]=errs[:5]
        for k,v in R.items():print(k,"=>",v)
        await b.close()
asyncio.run(main())

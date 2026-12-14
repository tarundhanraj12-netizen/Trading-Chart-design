import asyncio,json,subprocess,re
from playwright.async_api import async_playwright
class PD(dict):
    def __setitem__(s,k,v):print(k,'=>',v,flush=True);super().__setitem__(k,v)
STRIP=r"""(h=>h.replace(/<g opacity="[.0-9]+">/g,'').replace(/<\/g>/g,''))"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]);pg=await b.new_page(viewport={"width":1500,"height":950})
        errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.add_init_script("localStorage.setItem('sfpView','exec');localStorage.removeItem('sfpExSide');localStorage.removeItem('sfpExPs');localStorage.setItem('sfpExSym','EURUSD');localStorage.setItem('sfpExTf','m15');localStorage.setItem('sfpExWl2','1')")
        async def load():
            await pg.goto("http://127.0.0.1:8765/");await pg.wait_for_timeout(8000);await pg.select_option("[data-exsel]","EURUSD");await pg.wait_for_timeout(2500)
            await pg.evaluate("__T.EX.chart.timeScale().setVisibleLogicalRange({from:930,to:1010})");await pg.wait_for_timeout(900)
        await load();R=PD()
        state=lambda:pg.evaluate("(()=>{const s=n=>(document.querySelector(n)||{}).innerHTML||'';return {ov:document.querySelector('.exov').innerHTML,corner:s('.excorner'),tbl:s('.extbl'),zones:__T.EX.wlH||'',rules:JSON.stringify(__T.F.exRules('EURUSD',__T.F.exData('EURUSD'),__T.F.EC.news,__T.F.nyToday())),pos:[...__T.DRW.hosts.ex.svg.querySelectorAll('rect.fill')].filter(e=>e.getAttribute('fill')==='#089981'||e.getAttribute('fill')==='#f23645').map(e=>e.getAttribute('fill-opacity')).join(',')}})()")
        async def setop(k,v,commit=True):
            if not await pg.locator('.exlayp').count():await pg.click('[data-act="exlay"]');await pg.wait_for_timeout(300)
            await pg.evaluate("(([k,v,c])=>{const i=document.querySelector('[data-exop=\"'+k+'\"]');i.value=v;i.dispatchEvent(new Event('input',{bubbles:true}));if(c)i.dispatchEvent(new Event('change',{bubbles:true}))})(%s)"%json.dumps([k,v,commit]));await pg.wait_for_timeout(500)
        base=await state()
        R["overlay at 100%: ICT/zone shapes"]=await pg.evaluate("document.querySelector('.exov').children.length")
        res=[]
        for ict,zo in [(60,100),(30,100),(10,100),(100,50),(100,10),(30,30)]:
            await setop("ict",ict,False);await setop("zones",zo,False);st=await state()
            same=await pg.evaluate("(([a,b])=>%s(a)===%s(b))(%s)"%(STRIP,STRIP,json.dumps([st["ov"],base["ov"]])))
            groups=re.findall(r'<g opacity="([.0-9]+)">',st["ov"])
            res.append([ict,zo,groups,same,st["corner"]==base["corner"],st["zones"]==base["zones"],st["tbl"]==base["tbl"],st["rules"]==base["rules"]])
        R["[ICT%, Zones%, groups, shapes identical, corner same, zone list same, range table same, rules same]"]=res
        await setop("ict",50);await setop("zones",40);await pg.wait_for_timeout(800)
        await pg.screenshot(path="/tmp/t/s1/3B Layers sliders.png")
        await pg.keyboard.press("Escape");await pg.wait_for_timeout(300)
        await pg.screenshot(path="/tmp/t/s1/3B ICT 50 Zones 40.png")
        # visibility independent
        await pg.click('[data-act="exlay"]');await pg.wait_for_timeout(300);await pg.click('[data-exlay="ict"]');await pg.wait_for_timeout(500)
        off=await pg.evaluate("document.querySelector('.exov').innerHTML.includes('<g opacity=\"0.5\"')||document.querySelector('.exov').innerHTML.includes('<g opacity=\".5\"')")
        sl_hidden=not await pg.locator('[data-exop="ict"]').count()
        await pg.click('[data-exlay="ict"]');await pg.wait_for_timeout(500)
        R["ICT off: group gone / slider hidden / on again: value kept"]=[not off,sl_hidden,await pg.evaluate("document.querySelector('[data-exop=\"ict\"]').value"),re.findall(r'<g opacity="([.0-9]+)">',(await state())["ov"])]
        await pg.keyboard.press("Escape")
        # positions fill
        await pg.click('[data-act="exlay"]');await pg.wait_for_timeout(300)
        await setop("posFill",50);R["positions fill at 50%"]=(await state())["pos"]
        await setop("posFill",0);R["positions fill at 0%"]=(await state())["pos"]
        # drag still works on a position at 0? (hit area = the fill rect)
        await setop("posFill",35);await pg.keyboard.press("Escape");await pg.wait_for_timeout(300)
        await pg.screenshot(path="/tmp/t/s1/3B Positions fill 35.png")
        # focus
        await pg.keyboard.press("f");await pg.wait_for_timeout(1000)
        st=await state();R["Focus: groups / positions fill"]=[re.findall(r'<g opacity="([.0-9]+)">',st["ov"]),st["pos"]]
        await pg.screenshot(path="/tmp/t/s1/3B Focus keeps strength.png")
        await pg.keyboard.press("f");await pg.wait_for_timeout(800)
        R["settings/chart in the local store"]=subprocess.run("""python3 -c "import json;d=json.load(open('/tmp/fh/SFP Journal/local-journal/journal-data.json'));print(d.get('settings/chart'))" """,shell=True,capture_output=True,text=True).stdout.strip()
        await load()
        st=await state();R["after reload: groups / positions fill"]=[re.findall(r'<g opacity="([.0-9]+)">',st["ov"]),st["pos"]]
        # desk positions fill
        await pg.get_by_role("button",name="Chart desk",exact=True).click();await pg.wait_for_timeout(4000);await pg.select_option("#dkSym","EURUSD");await pg.wait_for_timeout(4000)
        R["Chart desk positions fill"]=await pg.evaluate("[...__T.DRW.hosts.dk.svg.querySelectorAll('rect.fill')].filter(e=>e.getAttribute('fill')==='#089981'||e.getAttribute('fill')==='#f23645').map(e=>e.getAttribute('fill-opacity')).slice(0,4).join(',')")
        # pixel check: the ICT layer alone, rendered at 100% and 50%
        ov=base["ov"];json.dump(ov,open("/tmp/t/ov100.json","w"))
        R["errors"]=errs[:4];await b.close()
asyncio.run(main())

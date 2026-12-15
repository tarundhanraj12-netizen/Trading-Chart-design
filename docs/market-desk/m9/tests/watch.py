"""M9 D checks (browser test, test data, fake home only). usage: watch.py <tag>
 net  : request log when the Chart tab opens (all tags): readFile / exists paths with counts -> out/m9/net_<tag>.json
 D    : (cand only) every row of the expanded card and every strip row vs the source (DK.data, plans(), Week tab DOM);
        bias change on the Week tab shows in the card and the strip; unloaded assets show the neutral dash and stay unloaded."""
import asyncio,json,sys,collections
from playwright.async_api import async_playwright
TAG=sys.argv[1];CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";O="<work>/harness/out/m9/"
URL="http://127.0.0.1:8765/"
EXP_JS=r"""(()=>{const out={};const A=__T.F.assets(),P=((__T.S.weeks[__T.F.weekOf(__T.F.nyToday())]||{}).plans)||{};
 for(const a of A){const D=__T.DK.data[a];let ps="—",cs="";
  if(D&&D.m15&&D.m15.length){const L=D.m15[D.m15.length-1],p=L[4];ps=p.toLocaleString("en-US",{minimumFractionDigits:D.dec,maximumFractionDigits:D.dec});
   const bk=Math.floor((L[0]+25200)/86400)*86400,d=D.d1||[];let pv=null;if(d.length){const l=d[d.length-1];pv=l[0]===bk?(d.length>1?d[d.length-2][4]:null):(l[0]<bk?l[4]:null)}
   if(pv){const c=(p-pv)/pv*100;cs=(c<0?"−":"+")+Math.abs(c).toFixed(2)+"%"}}
  const b=(P[a]||{}).bias;out[a]={ps,cs,bias:b==="long"||b==="short"?b:"",loaded:!!D}}
 return out})()"""
ROWS_JS=r"""(()=>{const g=(sel,f)=>[...document.querySelectorAll(sel)].map(f);
 const card=g('.mkr',e=>({a:e.dataset.mk,ps:e.querySelector('.mkp').textContent,cs:e.querySelector('.mkq').textContent,bias:e.querySelector('.mkb')?(e.querySelector('.mkb.sh')?'short':'long'):'',on:e.classList.contains('on'),cc:e.querySelector('.mkq').className}));
 const strip=g('.lsm',e=>({a:e.dataset.mk,code:e.querySelector('.lsc').textContent,bias:e.querySelector('.mkb')?(e.querySelector('.mkb.sh')?'short':'long'):'',on:e.classList.contains('on'),title:e.title,col:e.querySelector('.mkb')?getComputedStyle(e.querySelector('.mkb')).color:''}));
 return {card,strip}})()"""
async def main():
    res={}
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path=CHROME)
        pg=await br.new_page(viewport={"width":1440,"height":928});errs=[];pg.on("pageerror",lambda e:errs.append(str(e)[:200]))
        L=[];pg.on("request",lambda r:L.append((r.url.replace(URL,"/"),r.post_data or "")) if r.method=="POST" else None)
        await pg.goto(URL);await pg.evaluate("localStorage.setItem('sfpView','exec');localStorage.setItem('sfpExSym','US500');localStorage.setItem('sfpExL','')");await pg.reload();await pg.wait_for_timeout(16000)   # chart paint, then the staggered background fill (T-17)
        c=collections.Counter(u+" "+b for u,b in L if "live.json" not in b)
        res["net"]={"total_nonlive":sum(c.values()),"paths":dict(sorted(c.items()))}
        json.dump(res["net"],open(O+f"net_{TAG}.json","w"),indent=1)
        print("net",TAG,"non-live POSTs",sum(c.values()),"distinct",len(c),"csv readFile",sum(v for k,v in c.items() if ".csv" in k))
        if TAG!="cand":
            print("errs",errs);await br.close();return
        ok=True;fails=[]
        def chk(name,cond,det=""):
            nonlocal ok
            if not cond:ok=False;fails.append(name+" "+str(det))
            print(("PASS " if cond else "FAIL ")+name,det if not cond else "")
        async def compare(label):
            exp=await pg.evaluate(EXP_JS);got=await pg.evaluate(ROWS_JS);A=list(exp)
            chk(label+" card rows = assets()",[r["a"] for r in got["card"]]==A if got["card"] or label!="strip" else True,[r["a"] for r in got["card"]])
            chk(label+" strip rows = assets()",[r["a"] for r in got["strip"]]==A if got["strip"] else True)
            for r in got["card"]:
                e=exp[r["a"]];chk(f"{label} card {r['a']} price/chg/bias",(r["ps"],r["cs"],r["bias"])==(e["ps"],e["cs"],e["bias"]),(r,e))
            for r in got["strip"]:
                e=exp[r["a"]];chk(f"{label} strip {r['a']} bias+tip",r["bias"]==e["bias"] and r["title"].startswith(r["a"]+"  "+e["ps"]),(r,e))
            return exp,got
        exp,got=await compare("chart-open")
        res["loaded_on_open"]=[a for a,e in exp.items() if e["loaded"]]
        res["rows_on_open"]={r["a"]:[r["ps"],r["cs"],r["bias"]] for r in got["card"]}
        import os;DL=os.path.expanduser("~")  # placeholder
        CODE={"US100":"NQ","US500":"ES","US30":"YM","XAUUSD":"GC","USOIL":"CL"};D="<work>/fh/TradingCharts/data_live/"
        hasf={a:os.path.exists(D+CODE.get(a,a)+"_15m_ET.csv") for a in exp}
        res["has_files"]=hasf
        chk("every asset that has files shows price + change (T-17)",all((r["ps"]!="\u2014" and r["cs"]!="") for r in got["card"] if hasf[r["a"]]),[r["a"] for r in got["card"] if hasf[r["a"]] and r["ps"]=="\u2014"])
        chk("assets without files keep the dash, no error",all(r["ps"]=="\u2014" for r in got["card"] if not hasf[r["a"]]),[r["a"] for r in got["card"] if not hasf[r["a"]]])
        chk("unloaded assets show dash and no change text",all(r["ps"]=="—" and r["cs"]=="" for r in got["card"] if not exp[r["a"]]["loaded"]))
        chk("current asset highlighted (US500 only)",[r["a"] for r in got["card"] if r["on"]]==["US500"])
        chk("up/down colour class follows sign",all((r["cc"].endswith("dn")==(r["cs"][:1]=="−")) and (r["cs"]=="" or r["cc"].split()[-1] in("up","dn")) for r in got["card"]))
        # Week tab: bias for each asset as the Week tab shows it, then a bias change
        await pg.click('[data-view-go="plan"]');await pg.wait_for_timeout(2500)
        wk={}
        for a in exp:
            wk[a]=await pg.evaluate("(a=>{const b=document.querySelector('[data-wbias=\"'+a+'\"]');return b?[...b.classList].filter(c=>c!=='wkb')[0]+'|'+b.textContent:'missing'})(%s)"%json.dumps(a))
        chk("Week-tab bias == row bias for every asset",all((wk[a].split("|")[0] if wk[a].split("|")[0] in("long","short") else "")==exp[a]["bias"] for a in exp),{a:(wk[a],exp[a]["bias"]) for a in exp})
        res["week_bias"]=wk
        ws=await pg.evaluate("__T.S.ws");today_ws=await pg.evaluate("__T.F.weekOf(__T.F.nyToday())");chk("Week tab shows the current week (S.ws == weekOf(today))",ws==today_ws,(ws,today_ws))
        # change biases on the Week tab (US30: none -> long ; US500: short -> no bias) and see the rows follow
        await pg.click('[data-wbias="US30"]');await pg.wait_for_timeout(500)
        await pg.click('[data-wbias="US500"]');await pg.wait_for_timeout(500)
        await pg.click('[data-view-go="exec"]');await pg.wait_for_timeout(3000)
        exp2,got2=await compare("after-week-change")
        r30=[r for r in got2["card"] if r["a"]=="US30"][0];r500=[r for r in got2["card"] if r["a"]=="US500"][0]
        chk("US30 now long, US500 mark gone (card)",r30["bias"]=="long" and r500["bias"]=="",(r30,r500))
        # price data loaded by the Week tab / chart visit: re-compare against source with whatever is cached now
        res["loaded_after_week"]=[a for a,e in exp2.items() if e["loaded"]]
        # strip state
        await pg.click('[data-act="exl"]');await pg.wait_for_timeout(1500)
        exp3,got3=await compare("strip")
        s30=[r for r in got3["strip"] if r["a"]=="US30"][0]
        chk("strip US30 long mark, colour",s30["bias"]=="long",s30)
        await pg.click('[data-view-go="plan"]');await pg.wait_for_timeout(1500)
        await pg.click('[data-wbias="US500"]');await pg.wait_for_timeout(400);await pg.click('[data-wbias="US500"]');await pg.wait_for_timeout(500)   # wait -> long -> short
        await pg.click('[data-view-go="exec"]');await pg.wait_for_timeout(2500)
        got4=await pg.evaluate(ROWS_JS);s500=[r for r in got4["strip"] if r["a"]=="US500"][0]
        chk("strip US500 short mark back (#FF5C66)",s500["bias"]=="short" and s500["col"]=="rgb(255, 92, 102)",s500)
        # live in-place refresh: change the cached last close, wait for the 1.5 s timer, no render
        await pg.click('[data-act="exl"]');await pg.wait_for_timeout(1500)
        r0=await pg.evaluate("window.__rc")
        await pg.evaluate("(()=>{const D=__T.DK.data.US500,L=D.m15[D.m15.length-1];window.__old=L[4];L[4]=L[4]+10})()")
        await pg.wait_for_timeout(2200)
        r1=await pg.evaluate("window.__rc");exp5=await pg.evaluate(EXP_JS);got5=await pg.evaluate(ROWS_JS)
        c5=[r for r in got5["card"] if r["a"]=="US500"][0]
        chk("live refresh updates the price text in place (no render)",c5["ps"]==exp5["US500"]["ps"] and c5["cs"]==exp5["US500"]["cs"] and r1-r0<=0,(c5,exp5["US500"],r1-r0))
        await pg.evaluate("(()=>{const D=__T.DK.data.US500,L=D.m15[D.m15.length-1];L[4]=window.__old})()")
        chk("no page errors",not errs,errs)
        res["ok"]=ok;res["fails"]=fails
        print("OVERALL","PASS" if ok else "FAIL",len(fails),"fails")
        json.dump(res,open(O+"watch_cand.json","w"),indent=1,ensure_ascii=False)
        await br.close()
asyncio.run(main())

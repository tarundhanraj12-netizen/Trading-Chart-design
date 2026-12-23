// m37_every_tab.js <candidate.html> <base.html>: M37 (T-51) the perps in your list on every tab, by name and with an icon.
//  A forex unchanged: with no perps kept, Week, Calendar, Review and Insights render the same HTML as before M37 (base); the Journal too,
//    except the icon each market tile gains
//  B the perps kept (Nasdaq 100, BTC, Silver) show by name on Journal (with icons), Week, Calendar, Insights' asset filter and the Chart asset menu
//  C a perp that is the same market as a cTrader one takes its news (mkTw), session class and currencies
//  D icons: a twin perp shows its twin's badge; other perps get a drawn coin, element symbol or stock tile, each well-formed SVG
//  E Journal: Remove takes a perp out of the perps list (not the saved assets); Rename is ignored for a perp
//  F 0 page errors in every page. Prices are made up.
"use strict";
const fs=require("fs");const {open,suite,sleep}=require("./lite.js");
const APP=process.argv[2],BASE=process.argv[3];if(!APP||!BASE){console.error("usage: node m37_every_tab.js <candidate.html> <base.html>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8"),BHTML=fs.readFileSync(BASE,"utf8");const {ok,end}=suite("m37_every_tab");
const NOW=Date.UTC(2026,11,15,8,10)/1000;   // the harness clock: Tue 15 Dec 2026 08:10 New York
const M=(coin,o)=>Object.assign({id:"HL:"+coin,coin,px:100,prev:99,chg:1,vol:1,dec:2,lev:10,dex:coin.indexOf(":")>0?coin.split(":")[0]:"",ticker:coin.split(":").pop(),group:"Crypto",name:coin.split(":").pop(),short:coin.split(":").pop(),find:coin.toLowerCase(),venue:"Hyperliquid"},o);
const MK=[M("xyz:XYZ100",{px:25460,group:"Indices",name:"Nasdaq 100",short:"NQ",venue:"trade.xyz",tradeify:1}),M("BTC",{px:95123,prev:96000,dec:1,tradeify:9}),
  M("xyz:SILVER",{px:31.25,group:"Commodities",name:"Silver",short:"SI",venue:"trade.xyz"}),M("xyz:EUR",{px:1.0512,dec:4,group:"Currencies",name:"Euro",short:"EUR",venue:"trade.xyz"}),
  M("xyz:GOLD",{px:4301.5,group:"Commodities",name:"Gold",short:"GC",venue:"trade.xyz"})];
function rows(step,n,px){const out=[];let t=Math.floor(NOW/step)*step-(n-1)*step;for(let i=0;i<n;i++){const c=px*(1+((i*7919)%13-6)/4000);out.push([t,px,Math.max(px,c)*1.001,Math.min(px,c)*.999,c]);t+=step}return out}
function stub(calls){return w=>{w.fetch=u=>{u=String(u);calls.push(u);const ans=(c,j)=>Promise.resolve({ok:c===200,status:c,json:async()=>j,text:async()=>JSON.stringify(j)});
  if(u==="/api/perps/markets")return ans(200,{source:"Hyperliquid",markets:MK,tradeify_missing:[]});
  const m=u.match(/^\/api\/perps\/(chart|live)\?coin=(.+)$/);if(!m)return ans(404,{error:"not found"});
  const coin=decodeURIComponent(m[2]),k=MK.find(x=>x.coin===coin);if(!k)return ans(502,{error:"no such coin"});
  const D={dec:k.dec,m1:rows(60,300,k.px),m5:rows(300,300,k.px),m15:rows(900,300,k.px),h1:rows(3600,200,k.px),h4:rows(14400,100,k.px),d1:rows(86400,60,k.px)};
  if(m[1]==="chart")return ans(200,Object.assign({id:k.id,coin,source:"Hyperliquid"},D));
  const tails={};for(const t in D)if(t!=="dec")tails[t]=D[t].slice(-3);return ans(200,{id:k.id,coin,mid:k.px,dec:k.dec,tails})}}}
const KEEP=["HL:xyz:XYZ100","HL:BTC","HL:xyz:SILVER"];
const INFO={"HL:xyz:XYZ100":["Nasdaq 100","NQ","Indices","xyz","XYZ100"],"HL:xyz:SILVER":["Silver","SI","Commodities","xyz","SILVER"]};
const LS=(o)=>Object.assign({sfpPerps:JSON.stringify(KEEP),sfpPerpsInfo:JSON.stringify(INFO)},o||{});
const allErrs=[];
async function page(html,view,ls){const calls=[];const P=await open(html,{view,ls,before:stub(calls)});P.calls=calls;await sleep(3000);await P.settle();return P}
const done=P=>{allErrs.push(...P.errs);P.close()};
const ICON='span[style="display:inline-flex;flex:none;margin-right:6px"]';
/* what may differ and is not a change: the Week timeline's moving sheen (its gradient follows the animation clock), and the Insights filter's
   options now carry value="EURUSD" next to the same text EURUSD (the same option to the browser) */
const norm=h=>h.replace(/(<linearGradient id="wtsh\d+" gradientUnits="userSpaceOnUse") x1="[^"]*" y1="0" x2="[^"]*"/g,"$1").replace(/<option value="([^"]*)"((?: selected="")?)>\1<\/option>/g,"<option$2>$1</option>");
/* M42 (T-56) adds a + (Add markets) to the Week and Calendar Markets columns, puts the Journal's tiles and the Insights filter in type groups
   and splits the Journal's add tile in two; those additions are taken out, and the tiles and options put in one order, before comparing */
function m42(c){c.querySelectorAll(".mpopen,.mpgh,.addtile[data-mpopen]").forEach(x=>x.remove());
  c.querySelectorAll(".addtile[data-act=newasset]").forEach(x=>{if(x.textContent==="+ Your own symbol")x.textContent="+ Add asset"});
  c.querySelectorAll("optgroup").forEach(g=>{while(g.firstChild)g.parentNode.insertBefore(g.firstChild,g);g.remove()});
  const srt=(box,sel,key)=>{const L=[...box.querySelectorAll(":scope > "+sel)];if(!L.length)return;const at=L[L.length-1].nextSibling;L.sort((x,y)=>key(x)<key(y)?-1:key(x)>key(y)?1:0).forEach(x=>box.insertBefore(x,at))};
  c.querySelectorAll(".grid").forEach(g=>srt(g,".tile[data-asset]",x=>x.getAttribute("data-asset")));
  c.querySelectorAll("select[data-fasset]").forEach(s=>srt(s,"option",x=>x.value?"1"+x.value:"0"))}
function snap(P,noIcon){const out=[];for(const id of ["main","side"]){const e=P.$("#"+id);if(!e){out.push("");continue}const c=e.cloneNode(true);if(noIcon)c.querySelectorAll(ICON).forEach(x=>x.remove());m42(c);out.push(norm(c.innerHTML))}return out}
function firstDiff(a,b){let i=0;while(i<a.length&&a[i]===b[i])i++;return i>=a.length&&i>=b.length?"":"@"+i+" base:"+JSON.stringify(a.slice(Math.max(0,i-60),i+100))+" cand:"+JSON.stringify(b.slice(Math.max(0,i-60),i+100))}
const tileName=P=>P.$$("#main .tile[data-asset]").map(t=>[t.getAttribute("data-asset"),(t.querySelector(".nm")||{}).textContent,t.querySelector(ICON)]);
(async()=>{
  // A forex unchanged (no perps kept)
  {const TABS=[["plan","Week"],["cal","Calendar"],["review","Review"],["insights","Insights"],["week","Journal"]];let n=0;
    for(const [v,name] of TABS){const ls={sfpPerps:"[]"};const B=await page(BHTML,v,ls),C=await page(HTML,v,ls);
      let sb=snap(B,v==="week"),sc=snap(C,v==="week");
      for(let i=0;i<20&&(sb[0]!==sc[0]||sb[1]!==sc[1]);i++){await sleep(500);await B.settle(true);await C.settle(true);sb=snap(B,v==="week");sc=snap(C,v==="week")}   // let both finish their loads
      ok(sb[0].length>200&&sb[0]===sc[0]&&sb[1]===sc[1],"A"+(++n)+" "+name+" with no perps kept: the same HTML as before M37"+(v==="week"?" (apart from the tiles' new icons)":""),firstDiff(sb[0],sc[0])||firstDiff(sb[1],sc[1]));
      if(v==="week"){const T=tileName(C);ok(T.length===12&&T.every(t=>t[2]&&t[2].querySelector("svg,img,span")),"A"+(++n)+" Journal: each of the 12 market tiles gains an icon",T.map(t=>[t[0],!!t[2]]))}
      ok(!C.calls.some(u=>/\/api\/perps\//.test(u)),"A"+(++n)+" "+name+": no perps request with no perps kept",C.calls.filter(u=>/perps/.test(u)));
      ok(B.errs.length===0&&C.errs.length===0,"A"+(++n)+" "+name+": 0 page errors",B.errs.concat(C.errs));done(B);done(C)}}
  // B the perps kept, by name on every tab
  {const P=await page(HTML,"week",LS());const T=tileName(P),by=a=>T.find(t=>t[0]===a)||[];
    ok(by("HL:xyz:XYZ100")[1]==="Nasdaq 100"&&by("HL:BTC")[1]==="BTC-PERP"&&by("HL:xyz:SILVER")[1]==="Silver","B1 Journal: tiles for Nasdaq 100, BTC-PERP and Silver",T.map(t=>t.slice(0,2)));
    {const H=P.$$("#main .grid > .mpgh, #main .grid > .tile[data-asset]").map(e=>e.className==="mpgh"?"#"+e.textContent.split(" ")[0]:e.getAttribute("data-asset")),at=(a,g)=>{const i=H.indexOf(a);return i>0&&H.slice(0,i).filter(x=>x[0]==="#").pop()==="#"+g};
      ok(T.length===15&&at("HL:xyz:XYZ100","Indices")&&at("HL:xyz:SILVER","Commodities")&&at("HL:BTC","Crypto"),"B2 Journal (M42): the perps sit in their type groups among the 12 markets",H)}
    const ic=a=>(by(a)[2]||{}).innerHTML||"";
    ok(ic("HL:xyz:XYZ100")&&ic("HL:xyz:XYZ100")===ic("US100"),"B3 Journal: the Nasdaq 100 tile has the US100 icon",[ic("HL:xyz:XYZ100").slice(0,120),ic("US100").slice(0,120)]);
    ok(/<circle/.test(ic("HL:BTC"))&&/\u20bf/.test(ic("HL:BTC"))&&/>Ag</.test(ic("HL:xyz:SILVER")),"B4 Journal: BTC has a coin icon, Silver reads Ag",[ic("HL:BTC").slice(0,160),ic("HL:xyz:SILVER").slice(0,160)]);
    ok(!/HL:/.test(P.$("#main").textContent),"B5 Journal: no \"HL:\" id shows as text",P.$("#main").textContent.match(/.{0,40}HL:.{0,40}/));
    const pf=P.$$('#main [data-pfa]').map(b=>[b.getAttribute("data-pfa"),b.textContent]);
    ok(pf.some(x=>x[0]==="HL:xyz:XYZ100"&&x[1]==="Nasdaq 100")&&pf.some(x=>x[0]==="HL:BTC"&&x[1]==="BTC-PERP"),"B6 Journal: the Weekly profile buttons name the perps",pf.slice(-3));
    await P.click(P.$('#main .tile[data-asset="HL:xyz:XYZ100"]'));
    ok(P.$("#main .detail")&&!/HL:/.test(P.$("#main").textContent),"B7 Journal: with the Nasdaq 100 open, its card names it (no \"HL:\" text)",(P.$("#main").textContent.match(/.{0,50}HL:.{0,40}/g)||[]).slice(0,4));
    ok(P.errs.length===0,"B8 Journal: 0 page errors",P.errs);done(P)}
  {const P=await page(HTML,"plan",LS());const t=P.$("#main").textContent+((P.$("#side")||{}).textContent||"");
    const syms=P.$$("#main .wt-wl .wt-sym").map(e=>e.textContent),rail=P.$$('#main .wt-ra[data-wsel]').map(e=>[e.getAttribute("data-wsel"),e.textContent]);
    ok(["Nasdaq 100","BTC-PERP","Silver"].every(n=>syms.indexOf(n)>=0),"B9 Week: the Markets list names Nasdaq 100, BTC-PERP and Silver",syms);
    ok(!/HL:/.test(t),"B10 Week: no \"HL:\" id shows as text",t.match(/.{0,50}HL:.{0,40}/g));
    const row=a=>P.$$("#main .wt-wl").find(r=>r.querySelector('[data-wsel="'+a+'"]')),bd=a=>{const r=row(a),s=r&&r.querySelector("svg.wt-bdg");return s?s.outerHTML:""};
    ok(bd("HL:xyz:XYZ100")!==""&&bd("HL:xyz:XYZ100")===bd("US100")&&/<circle/.test(bd("HL:BTC"))&&/>Ag</.test(bd("HL:xyz:SILVER")),"B11 Week: Nasdaq 100 has US100's badge, BTC a coin, Silver Ag",[bd("HL:xyz:XYZ100").slice(0,80),bd("HL:BTC").slice(0,80)]);
    ok(!P.calls.includes("/api/perps/chart?coin=xyz%3AXYZ100")&&P.calls.includes("/api/perps/chart?coin=BTC"),"B12 Week: BTC's candles load from the server; the Nasdaq 100 perp's from his US100 files (M38)",P.calls.filter(u=>/perps/.test(u)));
    const px=a=>{const r=row(a);return r?r.querySelector(".wt-px").textContent:""};
    const pn=s=>parseFloat(String(s).replace(/,/g,""));
    ok(Math.abs(pn(px("HL:BTC"))/95123-1)<0.01&&Math.abs(pn(px("HL:xyz:XYZ100"))/21000-1)<0.01,"B13 Week: BTC-PERP shows its last price; Nasdaq 100 shows US100's (M38)",[px("HL:BTC"),px("HL:xyz:XYZ100")]);
    ok(P.errs.length===0,"B14 Week: 0 page errors",P.errs);done(P)}
  {const P=await page(HTML,"cal",LS());const t=P.$("#main").textContent+((P.$("#side")||{}).textContent||"");
    const syms=P.$$("#main .el-wl .el-sym").map(e=>e.textContent),rail=P.$$("#main .el-ra[data-a]").map(e=>e.getAttribute("data-a"));
    ok(["Nasdaq 100","BTC-PERP","Silver"].every(n=>syms.indexOf(n)>=0)||KEEP.every(a=>rail.indexOf(a)>=0)&&!/HL:/.test(t),"B15 Calendar: the markets list holds the three perps",[syms,rail]);
    if(syms.length)ok(["Nasdaq 100","BTC-PERP","Silver"].every(n=>syms.indexOf(n)>=0),"B16 Calendar: named Nasdaq 100, BTC-PERP and Silver",syms);
    ok(!/HL:/.test(t),"B17 Calendar: no \"HL:\" id shows as text",t.match(/.{0,50}HL:.{0,40}/g));
    const btn=P.$('#main [data-cx="asset"][data-a="HL:xyz:XYZ100"]');
    if(btn){await P.click(btn);const t2=P.$("#main").textContent+((P.$("#side")||{}).textContent||"");
      ok(!/HL:/.test(t2),"B18 Calendar: with the Nasdaq 100 chosen, no \"HL:\" id shows as text",(t2.match(/.{0,60}HL:.{0,40}/g)||[]).slice(0,4))}
    else ok(false,"B18 Calendar: a button to choose the Nasdaq 100");
    ok(P.errs.length===0,"B19 Calendar: 0 page errors",P.errs);done(P)}
  {const P=await page(HTML,"insights",LS());const o=P.$$("#main select option").map(x=>[x.value,x.textContent]);
    ok(o.some(x=>x[0]==="HL:xyz:XYZ100"&&x[1]==="Nasdaq 100")&&o.some(x=>x[0]==="HL:BTC"&&x[1]==="BTC-PERP")&&o.some(x=>x[0]==="HL:xyz:SILVER"&&x[1]==="Silver"),"B20 Insights: the asset filter has the perps by name",o.slice(-4));
    ok(o.some(x=>x[0]==="EURUSD"&&x[1]==="EURUSD")&&o[0][0]==="","B21 Insights: forex options keep their value and name; All assets first",o.slice(0,3));
    const sel=P.$$("#main select").find(s=>[...s.options].some(x=>x.value==="HL:BTC"));
    if(sel){sel.value="HL:BTC";await P.fire(sel,"change");const s2=P.$$("#main select").find(s=>[...s.options].some(x=>x.value==="HL:BTC"));
      ok(s2&&s2.value==="HL:BTC"&&!/HL:/.test(P.$("#main").textContent),"B22 Insights: filtering on BTC-PERP keeps it chosen, with no \"HL:\" text",[s2&&s2.value,(P.$("#main").textContent.match(/.{0,40}HL:.{0,40}/g)||[]).slice(0,3)])}
    else ok(false,"B22 Insights: an asset select to filter on");
    ok(P.errs.length===0,"B23 Insights: 0 page errors",P.errs);done(P)}
  {const P=await page(HTML,"exec",LS({sfpExSym:"EURUSD"}));await P.click(P.$('[data-act="exas"]'));await sleep(200);await P.settle(true);
    const R=P.$$(".exas [data-exsym]").map(b=>[b.getAttribute("data-exsym"),b.querySelector(".exasn").textContent.replace(/^\u2605/,"")]),g=a=>(R.find(r=>r[0]===a)||[])[1];
    ok(g("HL:xyz:XYZ100")==="Nasdaq 100"&&g("HL:BTC")==="BTC-PERP"&&g("HL:xyz:SILVER")==="Silver","B24 Chart: the asset menu lists Nasdaq 100, BTC-PERP and Silver",R.slice(-4));
    ok(R.length===15&&g("EURUSD")==="EURUSD","B25 Chart: and still the 12 markets",R.length);
    ok(P.errs.length===0,"B26 Chart: 0 page errors",P.errs);done(P)}
  // C twins, D icons (pure functions; one page with EUR kept too)
  {const P=await page(HTML,"plan",LS({sfpPerps:JSON.stringify(KEEP.concat("HL:xyz:EUR"))})),E=x=>{try{return P.ev(x)}catch(e){return"ERR "+e.message}};
    const tw={"HL:xyz:XYZ100":"US100","HL:xyz:GOLD":"XAUUSD","HL:flx:GOLD":"XAUUSD","HL:xyz:CL":"USOIL","HL:xyz:BRENTOIL":"USOIL","HL:xyz:SP500":"US500","HL:xyz:EUR":"EURUSD","EURUSD":"EURUSD","HL:BTC":"HL:BTC","HL:xyz:TSLA":"HL:xyz:TSLA"};
    const got={};for(const k in tw)got[k]=E('mkTw('+JSON.stringify(k)+')');
    ok(Object.keys(tw).every(k=>got[k]===tw[k]),"C1 mkTw: Nasdaq 100 = US100, gold = XAUUSD, WTI and Brent = USOIL, S&P 500 = US500, EUR = EURUSD; forex, BTC and stocks are themselves",got);
    // wkCls and curOf are block-scoped consts in the app (not reachable here); pvCls is what wkCls answers for a perp
    const cl={"HL:xyz:XYZ100":"Index","HL:xyz:GOLD":"Commodity","HL:BTC":"Crypto","HL:xyz:SILVER":"Commodity","HL:xyz:AAPL":"Stock"},gc={};for(const k in cl)gc[k]=E('pvCls('+JSON.stringify(k)+')');
    ok(Object.keys(cl).every(k=>gc[k]===cl[k]),"C2 session class: Nasdaq 100 Index (as US100), gold and Silver Commodity, BTC Crypto, a stock Stock",gc);
    const wk=P.$$("#main .wt-wl").map(r=>[r.querySelector("[data-wsel]").getAttribute("data-wsel"),r.querySelector(".wt-sc")?"graded":"ref"]);
    ok(wk.some(x=>x[0]==="HL:xyz:EUR")&&wk.every(x=>x[0]==="DXY"?x[1]==="ref":x[1]==="graded"),"C3 Week: the perps are graded like markets (only DXY is a reference)",wk);
    ok(P.errs.length===0,"C4 0 page errors",P.errs);done(P)}
  // C twin news on the Calendar: a twin perp shows the same events and notes as its cTrader market
  {const P=await page(HTML,"cal",LS({sfpPerps:JSON.stringify(KEEP.concat("HL:xyz:EUR"))}));
    const pick=async a=>{const b=P.$('#main [data-cx="asset"][data-a="'+a+'"]');if(!b)return"(no button for "+a+")";await P.click(b);await sleep(200);await P.settle(true);
      let t=P.$("#main").textContent;for(const [id,nm,tw] of [["HL:xyz:EUR","Euro","EURUSD"],["HL:xyz:XYZ100","Nasdaq 100","US100"]])t=t.split(id).join(tw).split(nm).join(tw);return t};
    const eu=await pick("EURUSD"),eup=await pick("HL:xyz:EUR"),nq=await pick("US100"),nqp=await pick("HL:xyz:XYZ100"),bt=await pick("HL:BTC");
    ok(eu.length>500&&eu===eup,"C5 Calendar: the EUR perp shows exactly EURUSD's events (EUR and USD news)",firstDiff(eu,eup));
    ok(nq.length>500&&nq===nqp,"C6 Calendar: the Nasdaq 100 perp shows exactly US100's events, auctions and earnings",firstDiff(nq,nqp));
    ok(/shows USD news\./.test(bt),"C7 Calendar: BTC-PERP (no twin) shows US dollar news",(bt.match(/.{0,30}shows .{0,40}/)||[])[0]);
    const s0=(P.$('#main [data-cx="asset"][data-a="HL:xyz:EUR"]')||{}).title,s1=(P.$('#main [data-cx="asset"][data-a="EURUSD"]')||{}).title;
    ok(s0&&s1&&s0.replace(/^\S+/,"")===s1.replace(/^\S+/,""),"C8 Calendar: the EUR perp's note names the same currencies as EURUSD's",[s0,s1]);
    ok(P.errs.length===0,"C9 0 page errors",P.errs);done(P)}
  {const P=await page(HTML,"plan",LS({sfpPerps:JSON.stringify(KEEP.concat("HL:xyz:EUR"))})),E=x=>{try{return P.ev(x)}catch(e){return"ERR "+e.message}};
    ok(E('mkName("HL:xyz:XYZ100")')==="Nasdaq 100"&&E('mkName("HL:BTC")')==="BTC-PERP"&&E('mkName("EURUSD")')==="EURUSD","C10 mkName: Nasdaq 100, BTC-PERP, EURUSD");
    // D icons
    ok(E('wtBadge("HL:xyz:XYZ100")')===E('wtBadge("US100")')&&E('wtBadge("HL:xyz:GOLD")')===E('wtBadge("XAUUSD")')&&E('wtBadge("HL:xyz:EUR")')===E('wtBadge("EURUSD")'),"D1 wtBadge: Nasdaq 100, gold and EUR perps show US100's, XAUUSD's and EURUSD's badge");
    ok(E('mkIcon("HL:xyz:XYZ100",16)')===E('mdSym("US100",16,"var(--card)")'),"D2 mkIcon: the Nasdaq 100 perp draws US100's icon");
    const sv={btc:E('mkIconSvg("HL:BTC",18)'),ag:E('mkIconSvg("HL:xyz:SILVER",18)'),aapl:E('mkIconSvg("HL:xyz:AAPL",18)'),ng:E('mkIconSvg("HL:xyz:NATGAS",18)'),doge:E('mkIconSvg("HL:FARTCOIN",18)'),nq:E('mkIconSvg("HL:xyz:XYZ100",18)')};
    ok(/^<svg[^>]*>/.test(sv.btc)&&/<circle/.test(sv.btc)&&/\u20bf/.test(sv.btc),"D3 BTC: a coin with \u20bf",sv.btc);
    ok(/<circle/.test(sv.ag)&&/>Ag</.test(sv.ag),"D4 Silver: a circle reading Ag",sv.ag);
    ok(/<rect/.test(sv.aapl)&&/>AA<|>AAP</.test(sv.aapl)&&!/<circle/.test(sv.aapl),"D5 a stock (AAPL): a tile with its ticker",sv.aapl);
    ok(/<path/.test(sv.ng),"D6 natural gas: a flame",sv.ng);
    ok(/width="18"/.test(sv.btc)&&/width="24"/.test(E('mkIconSvg("HL:BTC",24)')),"D7 sized as asked");
    const bad=[];for(const k in sv){const doc=new P.w.DOMParser().parseFromString(sv[k],"image/svg+xml");if(doc.getElementsByTagName("parsererror").length||doc.documentElement.localName!=="svg")bad.push(k)}
    ok(bad.length===0,"D8 each icon parses as well-formed SVG",bad);
    const h=P.d.createElement("div");h.innerHTML=Object.values(sv).join("");
    ok(h.querySelectorAll("svg").length===6&&[...h.querySelectorAll("svg")].every(s=>s instanceof P.w.SVGElement),"D9 each icon is an SVG element in the page");
    ok(P.errs.length===0,"D10 0 page errors",P.errs);done(P)}
  // E Journal: Remove and Rename for a perp
  {const P=await page(HTML,"week",LS());const st=()=>JSON.stringify(P.claude.store["settings/app"]),s0=st(),w0=P.claude.writes.filter(p=>p==="settings/app").length;
    await P.click(P.$('#main .tile[data-asset="HL:BTC"]'));
    ok(!!P.$('#main .detail [data-act="askrmasset"]'),"E1 the BTC-PERP card has Remove");
    await P.click(P.$('#main [data-act="askrmasset"]'));const conf=(P.$("#main .conf")||{}).textContent||"";
    ok(/BTC-PERP/.test(conf)&&!/HL:/.test(conf),"E2 the Remove question names BTC-PERP",conf);
    await P.click(P.$('#main [data-act="rmasset"]'));const pins=JSON.parse(P.w.localStorage.getItem("sfpPerps"));
    ok(pins.indexOf("HL:BTC")<0&&pins.indexOf("HL:xyz:XYZ100")>=0&&pins.indexOf("HL:xyz:SILVER")>=0,"E3 Remove takes HL:BTC out of the perps list and keeps the others",pins);
    ok(st()===s0&&P.claude.writes.filter(p=>p==="settings/app").length===w0,"E4 the saved settings (assets) are not changed",[s0,st()]);
    ok(!P.$('#main .tile[data-asset="HL:BTC"]')&&!P.$("#main .detail")&&P.$$("#main .tile[data-asset]").length===14,"E5 its tile and card are gone",P.$$("#main .tile[data-asset]").length);
    await P.click(P.$('#main .tile[data-asset="HL:xyz:XYZ100"]'));const rn=P.$('#main [data-act="rename"]');
    if(rn){await P.click(rn);const inp=P.$("#rename");if(inp)inp.value="NQX";const sv=P.$('#main [data-act="dorename"]');if(sv)await P.click(sv)}
    const pins2=JSON.parse(P.w.localStorage.getItem("sfpPerps")),T=tileName(P);
    ok(st()===s0&&JSON.stringify(pins2)==='["HL:xyz:XYZ100","HL:xyz:SILVER"]'&&T.some(t=>t[0]==="HL:xyz:XYZ100"&&t[1]==="Nasdaq 100")&&!T.some(t=>t[0]==="NQX"),"E6 renaming the Nasdaq 100 perp is ignored (settings, perps list and tile unchanged)",[pins2,T.slice(-2).map(t=>t.slice(0,2)),st()===s0]);
    ok(!P.claude.writes.some(p=>/^trades\//.test(p))&&!P.$("#rename"),"E7 no trade is rewritten; the rename box closes");
    ok(P.errs.length===0,"E8 0 page errors",P.errs);done(P)}
  ok(allErrs.length===0,"F1 0 page errors across every page opened",allErrs);
  end()})().catch(e=>{console.error(e);process.exit(1)});

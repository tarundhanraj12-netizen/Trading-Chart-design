// m35_perps.js <candidate.html> <base.html>: M35 (T-49) Hyperliquid perps on the Chart tab. Updated for M37 (T-51): no company names on screen.
//  A forex is unchanged: the MARKETS rows and the EURUSD chart data match the build before M35 (base), and no perps request is made for them
//  B the PERPS section: BTC-PERP, ETH-PERP and SOL-PERP to start, with the list's price and 24 h change
//  C All perps: every listed perp (busiest first), the search box filters in place, the star keeps or removes one (sfpPerps)
//  D a perp opens on the chart from the server's candles: names (BTC-PERP, Hyperliquid perp), timeframes, the space right of the last
//    daily candle includes weekends; drawings stay per market
//  E live: the running candle follows /api/perps/live every second
//  F a perp the server can't read shows "No Hyperliquid prices", names the reason, and nothing breaks; 0 page errors throughout
// Candles and prices are made up (the repository is public). Times are New York wall-clock written as UTC seconds, as the server sends them.
"use strict";
const fs=require("fs");const {open,suite,sleep}=require("./lite.js");
const APP=process.argv[2],BASE=process.argv[3];if(!APP||!BASE){console.error("usage: node m35_perps.js <candidate.html> <base.html>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8"),BHTML=fs.readFileSync(BASE,"utf8");const {ok,end}=suite("m35_perps");
const NOW=Date.UTC(2026,11,15,8,10)/1000;   // the harness clock: Tue 15 Dec 2026 08:10 New York
const MK=[["BTC",95123,96000,9e8,1],["ETH",3400.5,3300,5e8,1],["SOL",210.25,200,3e8,2],["DOGE",0.31234,0.3,2e8,5],["HYPE",28.5,29,1e8,3]];
function rows(coin,step,n,px){const out=[];let t=Math.floor(NOW/step)*step-(n-1)*step,p=px*0.97;for(let i=0;i<n;i++){const o=p,c=p*(1+((i*7919)%13-6)/2000);out.push([t,o,Math.max(o,c)*1.001,Math.min(o,c)*0.999,c]);p=c;t+=step}return out}
/* the chart stub keeps what each series was given: record the series so the check can read the candles the app drew */
function cap(w){const mk=w.LightweightCharts.createChart;w.__ser=[];w.LightweightCharts.createChart=(el,op)=>{const c=mk(el,op);return new Proxy(c,{get(t,k){const v=t[k];if(typeof k==="string"&&/^add\w*Series$/.test(k))return(...a)=>{const s=v(...a);w.__ser.push({k,s});return s};return v}})}}
const candles=P=>{const L=P.w.__ser.filter(x=>x.k==="addCandlestickSeries").map(x=>x.s.data().filter(b=>b.open!=null)).filter(d=>d.length);const d=L[L.length-1]||[],m=new Map();for(const b of d)m.set(b.time,b);return[...m.values()].sort((a,b)=>a.time-b.time)};
const space=P=>{const L=P.w.__ser.map(x=>x.s.data().filter(b=>b&&b.open==null&&b.value==null)).filter(d=>d.length);return(L[L.length-1]||[]).map(b=>b.time)};
const sym=P=>P.w.localStorage.getItem("sfpExSym");
function stub(st){return w=>{cap(w);w.fetch=u=>{u=String(u);st.calls.push(u);const ans=(code,j)=>Promise.resolve({ok:code===200,status:code,json:async()=>j,text:async()=>JSON.stringify(j)});
  if(u==="/api/perps/markets")return ans(200,{source:"Hyperliquid",markets:MK.map(([c,px,prev,vol,dec])=>({id:"HL:"+c,coin:c,px,prev,chg:(px-prev)/prev*100,vol,dec,lev:20}))});
  const m=u.match(/^\/api\/perps\/(chart|live)\?coin=(\w+)$/);if(!m)return ans(404,{error:"not found"});
  const k=MK.find(x=>x[0]===m[2]);if(!k)return ans(502,{error:"Hyperliquid didn't answer (test: no such coin)"});
  const D=st.D[m[2]]||(st.D[m[2]]={dec:k[4],m1:rows(m[2],60,600,k[1]),m5:rows(m[2],300,500,k[1]),m15:rows(m[2],900,400,k[1]),h1:rows(m[2],3600,300,k[1]),h4:rows(m[2],14400,200,k[1]),d1:rows(m[2],86400,120,k[1])});
  if(m[1]==="chart")return ans(200,Object.assign({id:"HL:"+m[2],coin:m[2],source:"Hyperliquid"},JSON.parse(JSON.stringify(D))));
  const tails={};for(const tf of ["m1","m5","m15","h1","h4","d1"]){const L=D[tf].slice(-3).map(r=>r.slice());if(st.liveClose){const r=L[L.length-1];r[4]=st.liveClose;r[2]=Math.max(r[2],st.liveClose)}tails[tf]=L}
  return ans(200,{id:"HL:"+m[2],coin:m[2],mid:st.liveClose||k[1],dec:k[4],tails})}}}
(async()=>{
  // A forex unchanged
  {const sb={calls:[],D:{}},sc={calls:[],D:{}};
    const B=await open(BHTML,{view:"exec",ls:{sfpExSym:"EURUSD",sfpExTf:"m15"},before:stub(sb)}),C=await open(HTML,{view:"exec",ls:{sfpExSym:"EURUSD",sfpExTf:"m15"},before:stub(sc)});
    // since M38 (T-52) the rows sit in groups by type and draw an 18 px icon, so the rows are compared by what they say: name, bias, price, change
    const FX12=["EURUSD","GBPUSD","USDJPY","AUDUSD","USDCHF","NZDUSD","XAUUSD","USOIL","US100","US500","US30","DXY"];
    const fx=P=>JSON.stringify(FX12.map(a=>{const b=P.$('#side .mkc [data-exsym="'+a+'"]');return b&&[b.querySelector(".mkn").textContent,b.querySelector(".mkp").textContent,b.querySelector(".mkq").textContent,b.querySelector(".mkq").className,b.title.split("  ").slice(1).join("  ")]})),ser=P=>JSON.stringify(candles(P));
    const full=P=>FX12.every(a=>{const b=P.$('#side .mkc [data-exsym="'+a+'"] .mkp');return b&&!b.classList.contains("na")});   // the background fill loads one market at a time
    for(let i=0;i<60&&!(full(B)&&full(C));i++)await sleep(500);
    ok(full(B)&&fx(B)===fx(C),"A1 the MARKETS rows for the 12 cTrader markets say the same as before (once all are loaded)",[fx(B),fx(C)]);
    ok(ser(B).length>1000&&ser(B)===ser(C),"A2 the EURUSD chart's candles are the same as before M35");
    ok(space(B).length>0&&JSON.stringify(space(C))===JSON.stringify(space(B)),"A3 the space right of the last EURUSD candle is the same (weekends still skipped)");
    ok(!sc.calls.some(u=>/chart|live/.test(u)),"A4 no perps candles are asked for while a forex market is on the chart",sc.calls);
    ok(B.errs.length===0&&C.errs.length===0,"A5 0 page errors",B.errs.concat(C.errs));B.close();C.close()}
  // B-E
  const st={calls:[],D:{}};const P=await open(HTML,{view:"exec",ls:{sfpExSym:"EURUSD",sfpExTf:"m15"},before:stub(st)});
  await sleep(200);await P.settle();
  {const R=P.$$("#side .pvl .mkr").map(b=>[b.querySelector(".mkn").textContent,b.querySelector(".mkp").textContent,b.querySelector(".mkq").textContent]);
    ok(/^Crypto3/.test(P.$('#side [data-wlg="cry"]').textContent),"B1 the perps sit in their type's group under MARKETS: Crypto (M38; no company name since M37)",P.$('#side [data-wlg="cry"]').textContent);
    ok(JSON.stringify(R.map(r=>r[0]))==='["BTC-PERP","ETH-PERP","SOL-PERP"]',"B2 BTC, ETH and SOL to start",R);
    ok(R[0][1]==="95,123.0"&&R[0][2]==="\u22120.91%"&&R[2][1]==="210.25"&&R[2][2]==="+5.13%","B3 price at the list's decimals and the change against 24 h ago",R);
    const fold=P.$('[data-act="exl"]');await P.click(fold);
    ok(P.$$(".lsmk.pvst .lsm").map(b=>b.getAttribute("data-exsym")).join()==="HL:BTC,HL:ETH,HL:SOL","B4 the folded strip shows the same three perps",P.$$(".lsmk.pvst .lsm").length);
    await P.click(P.$('[data-act="exl"]'));ok(!!P.$("#side .pvl"),"B5 unfolded again")}
  {await P.click(P.$('[data-pvpick]'));await sleep(100);await P.settle(true);
    const names=()=>P.$$("#side .pvls .mkr .mkn").map(e=>e.textContent);
    ok(P.$("[data-pvpick]").getAttribute("aria-expanded")==="true"&&JSON.stringify(names())==='["BTC","ETH","SOL","DOGE","HYPE"]',"C1 All perps lists every perp, busiest first",names());
    ok(/5 perps/.test(P.$("[data-pvq]").placeholder),"C2 the search box says how many there are",P.$("[data-pvq]").placeholder);
    const q=P.$("[data-pvq]");q.value="og";await P.fire(q,"input",true);
    ok(JSON.stringify(names())==='["DOGE"]'&&P.$("[data-pvq]")===q,"C3 typing filters the list in place (the box keeps its focus)",names());
    q.value="zzz";await P.fire(q,"input",true);ok(/No perp matches/.test(P.$("#side .pvls").textContent),"C4 no match says so");
    q.value="";await P.fire(q,"input",true);
    await P.click(P.$('[data-pvpin="HL:DOGE"]'),true);
    ok(P.$$("#side .pvl .mkn").map(e=>e.textContent).includes("DOGE-PERP")&&JSON.parse(P.w.localStorage.getItem("sfpPerps")).includes("HL:DOGE")&&P.$('[data-pvpin="HL:DOGE"]').getAttribute("aria-pressed")==="true","C5 the star keeps DOGE in the perps list (saved in this browser)");
    await P.click(P.$('[data-pvpin="HL:ETH"]'),true);
    ok(!P.$$("#side .pvl .mkn").map(e=>e.textContent).includes("ETH-PERP")&&!JSON.parse(P.w.localStorage.getItem("sfpPerps")).includes("HL:ETH"),"C6 the star again takes ETH out")}
  {await P.click(P.$('#side .pvls [data-exsym="HL:BTC"]'));await sleep(300);await P.settle();
    ok(sym(P)==="HL:BTC"&&!P.$("#side .pvpk"),"D1 picking BTC opens it on the chart and closes the finder",sym(P));
    ok(st.calls.includes("/api/perps/chart?coin=BTC"),"D2 the candles come from the server's perps chart",st.calls.filter(u=>/chart/.test(u)));
    const cs=candles(P);
    ok(cs.length===400&&cs[399].time===st.D.BTC.m15[399][0]&&cs[0].open===st.D.BTC.m15[0][1],"D3 the chart shows the 400 15m candles as sent",[cs.length,cs[399]]);
    ok(/BTC-PERP/.test(P.$(".tbas b").textContent)&&P.$(".tbas small").textContent==="Perp","D4 toolbar: BTC-PERP, Perp",P.$(".tbas").textContent);
    ok(/BTC-PERP/.test((P.$(".exlg")||{}).textContent||""),"D5 the legend names BTC-PERP",(P.$(".exlg")||{}).textContent);
    ok(P.$('#side .pvl [data-exsym="HL:BTC"]').classList.contains("on"),"D6 its row is marked as the one on the chart");
    await P.click(P.$('[data-extf="h1"]'));ok(candles(P).length===300,"D7 1H shows the 1H candles",candles(P).length);
    await P.click(P.$('[data-extf="d1"]'));const fut=space(P);
    ok(candles(P).length===120&&fut.length&&fut.some(t=>new Date(t*1000).getUTCDay()===6),"D8 D shows the daily candles; the space after them includes Saturday (perps trade every day)",fut);
    await P.click(P.$('[data-extf="m15"]'));
    ok(P.errs.length===0,"D9 0 page errors",P.errs)}
  {st.liveClose=99999;await sleep(2300);await P.settle(true);
    const cs=candles(P),L=cs[cs.length-1];
    ok(L&&L.close===99999,"E1 the running candle follows the server's live answer within about a second",L);
    ok(st.calls.some(u=>u==="/api/perps/live?coin=BTC"),"E2 live answers are asked for the perp on the chart only");
    ok(/99,999/.test(P.$('#side .pvl [data-exsym="HL:BTC"] .mkp').textContent),"E3 its PERPS row shows the live price",P.$('#side .pvl [data-exsym="HL:BTC"] .mkp').textContent);
    await P.click(P.$('#side [data-exsym="EURUSD"]'));await sleep(300);await P.settle();const n=st.calls.length;await sleep(2200);
    ok(sym(P)==="EURUSD"&&!st.calls.slice(n).some(u=>/live/.test(u)),"E4 back on EURUSD, the perps live reads stop",st.calls.slice(n));
    ok(P.errs.length===0,"E5 0 page errors",P.errs);P.close()}
  // F a perp the server can't read
  {const s2={calls:[],D:{}};const Q=await open(HTML,{view:"exec",ls:{sfpExSym:"HL:NOPE",sfpPerps:'["HL:NOPE","HL:BTC"]'},before:stub(s2)});await sleep(300);await Q.settle();
    const e=Q.$(".exempty");
    ok(e&&!e.hidden&&/No prices for NOPE-PERP/.test(e.textContent)&&/no such coin/.test(e.textContent),"F1 the chart says Hyperliquid had no prices, and why",e&&e.textContent);
    ok(!/cTrader/.test(e.textContent),"F2 it doesn't point to the cTrader files");
    await Q.click(Q.$('#side [data-exsym="HL:BTC"]'));await sleep(300);await Q.settle();
    ok(sym(Q)==="HL:BTC"&&candles(Q).length===400,"F3 another perp still opens",[sym(Q),candles(Q).length]);
    ok(Q.errs.length===0,"F4 0 page errors",Q.errs);Q.close()}
  end()})().catch(e=>{console.error(e);process.exit(1)});

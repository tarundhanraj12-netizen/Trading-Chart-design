// m38_watchlist.js <candidate.html>: M38 (T-52) the Chart tab's Markets card in groups by market type.
//  A groups and rows: This week (starred in the plan), Indices, Commodities, Crypto, Forex, in that order; each of the 12 cTrader markets
//    once outside This week; perps in their type's group; rows keep data-exsym / data-mk / .mkn / .mkp / .mkq; no company names
//  B a group folds on its header, the fold is kept (sfpWlFold) across a re-render and a reload; a broken value is ignored
//  C the search box finds his markets by symbol or full name (gold, euro, nasdaq, btc), lists All perps under them, Escape clears it
//  D a perp that is the same contract as one of his (Nasdaq 100 perp -> US100) is shown once, as his market, unless it is on the chart;
//    Brent, which shares WTI's news but not its prices, keeps its own row (M40)
//  E "+" opens and closes the list of markets to add; picking a row there opens it on the chart and closes the list
//  F clicking a row opens that market on the chart; 0 page errors
// Prices are made up (the repository is public).
"use strict";
const fs=require("fs");const {open,suite,sleep}=require("./lite.js");
const APP=process.argv[2];if(!APP){console.error("usage: node m38_watchlist.js <candidate.html>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8");const {ok,end}=suite("m38_watchlist");
const NOW=Date.UTC(2026,11,15,8,10)/1000;
const MK=[["BTC",95123,96000,9e8,1,"Crypto"],["ETH",3400.5,3300,5e8,1,"Crypto"],["SOL",210.25,200,3e8,2,"Crypto"],["DOGE",0.31234,0.3,2e8,5,"Crypto"],
  ["xyz:XYZ100",21010,20950,1e8,1,"Indices","Nasdaq 100","NQ"],["xyz:NVDA",138.2,136,5e7,2,"Stocks and more","NVIDIA","NVDA"],["xyz:BRENTOIL",74.1,73.2,4e7,2,"Commodities","Brent crude oil","BRENT"]];
function rows(step,n,px){const out=[];let t=Math.floor(NOW/step)*step-(n-1)*step,p=px*0.97;for(let i=0;i<n;i++){const o=p,c=p*(1+((i*7919)%13-6)/2000);out.push([t,o,Math.max(o,c)*1.001,Math.min(o,c)*0.999,c]);p=c;t+=step}return out}
function stub(w){w.fetch=u=>{u=String(u);const ans=(code,j)=>Promise.resolve({ok:code===200,status:code,json:async()=>j,text:async()=>JSON.stringify(j)});
  if(u==="/api/perps/markets")return ans(200,{markets:MK.map(([c,px,prev,vol,dec,g,name,short],i)=>({id:"HL:"+c,coin:c,px,prev,chg:(px-prev)/prev*100,vol,dec,lev:20,group:g,dex:c.indexOf(":")>0?c.split(":")[0]:"",name:name||c,short:short||c,tradeify:i<3?i:undefined,find:(name||c).toLowerCase()}))});
  const m=u.match(/^\/api\/perps\/(chart|live)\?coin=([\w%:]+)$/);if(!m)return ans(404,{error:"not found"});const c=decodeURIComponent(m[2]),k=MK.find(x=>x[0]===c);if(!k)return ans(502,{error:"no such coin"});
  const D={dec:k[4],m1:rows(60,300,k[1]),m5:rows(300,300,k[1]),m15:rows(900,300,k[1]),h1:rows(3600,200,k[1]),h4:rows(14400,100,k[1]),d1:rows(86400,60,k[1])};
  if(m[1]==="chart")return ans(200,Object.assign({id:"HL:"+c,coin:c},D));const tails={};for(const tf of ["m1","m5","m15","h1","h4","d1"])tails[tf]=D[tf].slice(-2);return ans(200,{id:"HL:"+c,coin:c,mid:k[1],dec:k[4],tails})}}
const heads=P=>P.$$("#side .wlg").map(b=>b.getAttribute("data-wlg")+":"+b.querySelector("em").textContent);
const inGroup=(P,k)=>{const g=P.$('#side .wlgr[data-wlk="'+k+'"]');return g?[...g.querySelectorAll(".mkr")].map(b=>b.getAttribute("data-exsym")):null};
const FX12=["EURUSD","GBPUSD","USDJPY","AUDUSD","USDCHF","NZDUSD","XAUUSD","USOIL","US100","US500","US30","DXY"];
async function page(ls){const P=await open(HTML,{view:"exec",ls:Object.assign({sfpExSym:"EURUSD",sfpExTf:"m15"},ls||{}),before:stub});await sleep(300);await P.settle();return P}
(async()=>{
  let P=await page();
  {ok(JSON.stringify(heads(P))==='["week:2","idx:4","cmd:2","cry:3","fx:6"]',"A1 groups in order with counts: This week 2, Indices 4, Commodities 2, Crypto 3, Forex 6",heads(P));
    ok(JSON.stringify(inGroup(P,"week"))==='["US100","EURUSD"]'||JSON.stringify(inGroup(P,"week"))==='["EURUSD","US100"]',"A2 This week holds the two markets starred in the plan",inGroup(P,"week"));
    ok(JSON.stringify(inGroup(P,"idx"))==='["US100","US500","US30","DXY"]'&&JSON.stringify(inGroup(P,"cmd"))==='["XAUUSD","USOIL"]'&&JSON.stringify(inGroup(P,"fx"))==='["EURUSD","GBPUSD","USDJPY","AUDUSD","USDCHF","NZDUSD"]',"A3 indices, commodities and forex in his own order",[inGroup(P,"idx"),inGroup(P,"cmd"),inGroup(P,"fx")]);
    ok(JSON.stringify(inGroup(P,"cry"))==='["HL:BTC","HL:ETH","HL:SOL"]',"A4 his three perps in Crypto",inGroup(P,"cry"));
    const outside=P.$$('#side .wlgr:not([data-wlk="week"]) .mkr').map(b=>b.getAttribute("data-exsym"));
    ok(FX12.every(a=>outside.filter(x=>x===a).length===1),"A5 each of the 12 cTrader markets once outside This week",outside);
    ok(P.$$("#side .wlc .mkr").every(b=>b.getAttribute("data-mk")&&b.querySelector(".mkn")&&b.querySelector(".mkp")&&b.querySelector(".mkq")),"A6 every row keeps data-mk, .mkn, .mkp and .mkq (live prices update in place)");
    ok(!/Hyperliquid|Tradeify|trade\.xyz|cTrader/i.test(P.$("#side .wlc").textContent+P.$$("#side .wlc [title]").map(e=>e.title).join(" ")),"A7 no company name in the card or its tooltips");
    ok(/Euro \/ US Dollar/.test(P.$('#side .wlc [data-exsym="EURUSD"]').title)&&/S&P 500/.test(P.$('#side .wlc [data-exsym="US500"]').title),"A8 tooltips give the full name");}
  // B fold
  {await P.click(P.$('#side [data-wlg="fx"]'),true);
    ok(P.$('#side [data-wlg="fx"]').getAttribute("aria-expanded")==="false"&&!inGroup(P,"fx").length&&P.w.localStorage.getItem("sfpWlFold")==='["fx"]',"B1 Forex folds on its header and the fold is stored",P.w.localStorage.getItem("sfpWlFold"));
    await P.click(P.$('#side [data-exsym="US500"]'));await sleep(200);await P.settle();
    ok(P.$('#side [data-wlg="fx"]').getAttribute("aria-expanded")==="false"&&P.w.localStorage.getItem("sfpExSym")==="US500","B2 still folded after picking another market (a full re-render)");
    P.close();P=await page({sfpWlFold:'["fx","cry"]'});
    ok(!inGroup(P,"fx").length&&!inGroup(P,"cry").length&&inGroup(P,"idx").length===4,"B3 the fold is kept across a reload");
    await P.click(P.$('#side [data-wlg="fx"]'),true);ok(inGroup(P,"fx").length===6&&P.w.localStorage.getItem("sfpWlFold")==='["cry"]',"B4 unfolding stores it too");
    P.close();P=await page({sfpWlFold:'{"x":1'});ok(heads(P).length===5&&P.errs.length===0,"B5 a broken stored value is ignored")}
  // C search
  {const q=P.$("#side .wlc [data-pvq]");const type=async v=>{q.value=v;await P.fire(q,"input",true)};
    await type("gold");ok(P.$$("#side .wlb > .mkl .mkr, #side .wlb > div.mkl .mkr").map(b=>b.getAttribute("data-exsym")).join()==="XAUUSD"&&!!P.$("#side .wlb .pvls"),"C1 gold finds XAUUSD, with All perps under it",P.$$("#side .wlb .mkr").map(b=>b.getAttribute("data-exsym")));
    await type("euro");ok(P.$$("#side .wlb > .mkl .mkr").map(b=>b.getAttribute("data-exsym")).join()==="EURUSD","C2 euro finds EURUSD");
    await type("nasdaq");ok(P.$$("#side .wlb > .mkl .mkr").map(b=>b.getAttribute("data-exsym")).join()==="US100"&&/Nasdaq 100/.test(P.$("#side .wlb .pvls").textContent),"C3 nasdaq finds US100, and the Nasdaq 100 perp under All perps",P.$$("#side .wlb .mkr").map(b=>b.getAttribute("data-exsym")));
    await type("btc");ok(P.$$("#side .wlb > .mkl .mkr").map(b=>b.getAttribute("data-exsym")).join()==="HL:BTC","C4 btc finds his BTC perp");
    ok(P.$("#side .wlc [data-pvq]")===q,"C5 the box keeps its place (typing doesn't redraw it)");
    await type("zzzz");ok(/None of your markets match/.test(P.$("#side .wlb").textContent),"C6 no match says so");
    q.dispatchEvent(new P.w.KeyboardEvent("keydown",{key:"Escape",bubbles:true}));await P.settle(true);
    ok(q.value===""&&heads(P).length===5,"C7 Escape clears the search and the groups come back")}
  // D twins
  {P.close();P=await page({sfpPerps:'["HL:BTC","HL:xyz:XYZ100"]'});await sleep(300);await P.settle();
    ok(!P.$('#side .wlc [data-exsym="HL:xyz:XYZ100"]')&&JSON.stringify(inGroup(P,"idx"))==='["US100","US500","US30","DXY"]',"D1 the Nasdaq 100 perp he keeps is shown once, as his US100",inGroup(P,"idx"));
    P.close();P=await page({sfpPerps:'["HL:BTC","HL:xyz:XYZ100"]',sfpExSym:"HL:xyz:XYZ100"});await sleep(500);await P.settle();
    ok(inGroup(P,"idx").indexOf("HL:xyz:XYZ100")>=0&&P.$('#side .wlc [data-exsym="HL:xyz:XYZ100"]').classList.contains("on"),"D2 while it is on the chart it has its own row in Indices, marked as current",inGroup(P,"idx"));
    ok(inGroup(P,"stk")===null||inGroup(P,"stk").length===0,"D3 no empty groups are drawn");
    P.close();P=await page({sfpPerps:'["HL:BTC","HL:xyz:BRENTOIL"]'});await sleep(300);await P.settle();
    ok(JSON.stringify(inGroup(P,"cmd"))==='["XAUUSD","USOIL","HL:xyz:BRENTOIL"]',"D4 (M40) Brent, which charts from its own prices, keeps its own row under Commodities beside his WTI",inGroup(P,"cmd"))}
  // E +
  {const plus=P.$("#side .wlc [data-pvpick]");await P.click(plus);await sleep(100);await P.settle(true);
    ok(P.$("#side .wlc [data-pvpick]").getAttribute("aria-expanded")==="true"&&P.$$("#side .wlb .pvls .mkr").length===MK.length,"E1 + opens the list of every market to add",P.$$("#side .wlb .pvls .mkr").length);
    await P.click(P.$('#side .pvls [data-exsym="HL:DOGE"]'));await sleep(300);await P.settle();
    ok(P.w.localStorage.getItem("sfpExSym")==="HL:DOGE"&&!P.$("#side .pvls")&&inGroup(P,"cry").indexOf("HL:DOGE")>=0,"E2 picking DOGE opens it on the chart, closes the list, and shows it in Crypto",inGroup(P,"cry"));
    await P.click(P.$("#side .wlc [data-pvpick]"));await sleep(100);await P.settle(true);await P.click(P.$("#side .wlc [data-pvpick]"));await sleep(100);await P.settle(true);
    ok(!P.$("#side .pvls")&&P.$("#side .wlc [data-pvpick]").getAttribute("aria-expanded")==="false","E3 + again closes it")}
  // F
  {await P.click(P.$('#side .wlc [data-exsym="GBPUSD"]'));await sleep(200);await P.settle();
    ok(P.w.localStorage.getItem("sfpExSym")==="GBPUSD"&&P.$('#side .wlc [data-exsym="GBPUSD"]').classList.contains("on"),"F1 a row opens its market on the chart and is marked");
    ok(P.errs.length===0,"F2 0 page errors",P.errs)}
  P.close();end()})();

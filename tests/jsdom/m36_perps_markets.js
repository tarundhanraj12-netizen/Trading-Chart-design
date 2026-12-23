// m36_perps_markets.js <candidate.html>: M36 (T-50) every Hyperliquid perp in All perps, Tradeify Perps' markets first.
//  A All perps opens on a Tradeify Perps group in Tradeify's order, says which Tradeify markets Hyperliquid doesn't list, then the rest by group
//  B the search finds the Nasdaq 100 by NQ, US100 or nasdaq, oil by oil or CL, gold by gold or XAUUSD, the S&P 500 by ES
//  C a builder-market perp opens on the chart from its own coin (xyz:XYZ100); toolbar "Nasdaq 100 perp · xyz"; its row says "Nasdaq 100"
//  D crypto rows keep "BTC-PERP"; 0 page errors. Prices are made up.
"use strict";
const fs=require("fs");const {open,suite,sleep}=require("./lite.js");
const APP=process.argv[2];if(!APP){console.error("usage: node m36_perps_markets.js <candidate.html>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8");const {ok,end}=suite("m36_perps_markets");
const NOW=Date.UTC(2026,11,15,8,10)/1000;
const M=(coin,o)=>Object.assign({id:"HL:"+coin,coin,px:100,prev:99,chg:1,vol:1,dec:2,lev:10,dex:coin.indexOf(":")>0?coin.split(":")[0]:"",ticker:coin.split(":").pop(),group:"Crypto",name:coin.split(":").pop(),short:coin.split(":").pop(),find:coin.toLowerCase(),venue:"Hyperliquid"},o);
const MK=[M("xyz:SP500",{px:6900.25,group:"Indices",name:"S&P 500",short:"ES",find:"sp500 xyz:sp500 xyz s&p 500 es us500 spx tradeify",tradeify:0,venue:"trade.xyz"}),
  M("xyz:XYZ100",{px:25460,group:"Indices",name:"Nasdaq 100",short:"NQ",find:"xyz100 xyz:xyz100 xyz nasdaq 100 nq us100 ndx tradeify",tradeify:1,venue:"trade.xyz"}),
  M("xyz:GOLD",{px:4301.5,group:"Commodities",name:"Gold",short:"GC",find:"gold xyz:gold xyz gc xau xauusd tradeify",tradeify:2,venue:"trade.xyz"}),
  M("xyz:CL",{px:70.12,group:"Commodities",name:"WTI crude oil",short:"CL",find:"cl xyz:cl xyz wti crude oil usoil tradeify",tradeify:3,venue:"trade.xyz"}),
  M("BTC",{px:95123,prev:96000,dec:1,find:"btc tradeify",tradeify:9}),
  M("xyz:TSLA",{px:450.2,group:"Stocks and more",name:"Tesla",find:"tsla xyz:tsla xyz tesla tradeify",tradeify:26,venue:"trade.xyz"}),
  M("flx:GOLD",{px:4300.5,group:"Commodities",name:"Gold",short:"GC",find:"gold flx:gold flx gc xau xauusd",venue:"Felix"}),
  M("xyz:JP225",{px:39000,group:"Indices",name:"Japan 225",short:"NK",find:"jp225 xyz japan 225 nk nikkei"}),
  M("ETH",{px:3400.5,prev:3300,find:"eth tradeify",tradeify:10}),M("DOGE",{px:.31,dec:5,find:"doge"})];
function rows(step,n,px){const out=[];let t=Math.floor(NOW/step)*step-(n-1)*step;for(let i=0;i<n;i++){out.push([t,px,px*1.001,px*.999,px]);t+=step}return out}
const calls=[];
function stub(w){w.fetch=u=>{u=String(u);calls.push(u);const ans=(c,j)=>Promise.resolve({ok:c===200,status:c,json:async()=>j});
  if(u==="/api/perps/markets")return ans(200,{source:"Hyperliquid",markets:MK,tradeify_missing:["Silver","SpaceX"]});
  const m=u.match(/^\/api\/perps\/(chart|live)\?coin=(.+)$/),coin=m&&decodeURIComponent(m[2]),k=MK.find(x=>x.coin===coin);if(!k)return ans(502,{error:"no such coin"});
  const D={dec:2,m1:rows(60,300,k.px),m5:rows(300,300,k.px),m15:rows(900,300,k.px),h1:rows(3600,200,k.px),h4:rows(14400,100,k.px),d1:rows(86400,60,k.px)};
  if(m[1]==="chart")return ans(200,Object.assign({id:k.id,coin,source:"Hyperliquid"},D));
  const tails={};for(const t in D)tails[t]=D[t].slice(-3);return ans(200,{id:k.id,coin,mid:k.px,tails})}}
(async()=>{
  const P=await open(HTML,{view:"exec",ls:{sfpExSym:"EURUSD"},before:stub});await sleep(200);await P.settle();
  await P.click(P.$("[data-pvpick]"));await sleep(100);await P.settle(true);
  const heads=()=>P.$$("#side .pvls .pvgh").map(e=>e.textContent),names=()=>P.$$("#side .pvls .mkr .mkn").map(e=>e.textContent);
  ok(heads()[0]==="Tradeify Perps \u00b7 7","A1 All perps opens on the Tradeify Perps group",heads());
  ok(JSON.stringify(names().slice(0,6))==='["S&P 500","Nasdaq 100","Gold","WTI crude oil","BTC","ETH"]',"A2 in Tradeify's order, with plain names",names());
  ok(/Not on Hyperliquid right now: Silver, SpaceX/.test(P.$("#side .pvls").textContent),"A3 names the Tradeify markets Hyperliquid doesn't list");
  ok(JSON.stringify(heads().slice(1))==='["Other indices \u00b7 1","Other commodities \u00b7 1","Other crypto \u00b7 1"]'&&names().length===MK.length,"A4 then every other perp by group, each once",[heads(),names()]);
  const q=P.$("[data-pvq]"),find=async t=>{q.value=t;await P.fire(q,"input",true);return names()};
  ok((await find("nq"))[0]==="Nasdaq 100"&&(await find("US100"))[0]==="Nasdaq 100"&&(await find("nasdaq"))[0]==="Nasdaq 100","B1 NQ, US100 and nasdaq find the Nasdaq 100");
  ok(JSON.stringify(await find("oil"))==='["WTI crude oil"]'&&(await find("cl"))[0]==="WTI crude oil","B2 oil and CL find WTI crude oil");
  ok(JSON.stringify(await find("gold"))==='["Gold","Gold"]'&&(await find("xauusd")).length===2,"B3 gold and XAUUSD find both gold perps (Tradeify's first)",await find("gold"));
  ok((await find("es"))[0]==="S&P 500","B4 ES finds the S&P 500 first",await find("es"));
  ok((await find("tesla"))[0]==="Tesla","B5 a stock by its company name");
  await find("");
  await P.click(P.$('#side .pvls [data-exsym="HL:xyz:XYZ100"]'));await sleep(300);await P.settle();
  ok(P.w.localStorage.getItem("sfpExSym")==="HL:xyz:XYZ100"&&calls.includes("/api/perps/chart?coin=xyz%3AXYZ100"),"C1 the Nasdaq 100 opens from its own coin, xyz:XYZ100",calls.filter(u=>/chart/.test(u)));
  ok(P.$(".tbas b").textContent==="Nasdaq 100 perp \u00b7 xyz","C2 toolbar: Nasdaq 100 perp \u00b7 xyz",P.$(".tbas b").textContent);
  ok(P.$('#side .pvl [data-exsym="HL:xyz:XYZ100"] .mkn').textContent==="Nasdaq 100"&&/xyz:XYZ100 on trade\.xyz/.test(P.$('#side .pvl [data-exsym="HL:xyz:XYZ100"]').title),"C3 its row says Nasdaq 100; the tooltip names the coin and the market",P.$('#side .pvl [data-exsym="HL:xyz:XYZ100"]').title);
  ok(P.$('#side .pvl [data-exsym="HL:xyz:XYZ100"] .mkbg').textContent==="NQ","C4 its badge reads NQ");
  ok(P.$('#side .pvl [data-exsym="HL:BTC"] .mkn').textContent==="BTC-PERP","D1 crypto rows keep BTC-PERP");
  ok(P.errs.length===0,"D2 0 page errors",P.errs);P.close();end()})().catch(e=>{console.error(e);process.exit(1)});

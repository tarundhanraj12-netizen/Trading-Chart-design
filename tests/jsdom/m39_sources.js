// m39_sources.js <candidate.html>: M39 (T-53) each perp takes its candles from the best source for its kind.
//  A the Nasdaq 100 perp charts his cTrader US100 candles (same as the US100 chart), asks the server for nothing, follows the live feed's market row
//  B Brent (no cTrader twin) still charts from the server
//  C with his US100 files missing, the Nasdaq 100 perp falls back to the server's candles
//  D an older server (rejects "xyz:" names, no version) -> the chart says to run the install command again; 0 page errors. Made-up prices.
"use strict";
const fs=require("fs");const {open,suite,sleep}=require("./lite.js");
const APP=process.argv[2];if(!APP){console.error("usage: node m39_sources.js <candidate.html>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8");const {ok,end}=suite("m39_sources");
const NOW=Date.UTC(2026,11,15,8,10)/1000;
const INFO=JSON.stringify({"HL:xyz:XYZ100":["Nasdaq 100","NQ","Indices","xyz","XYZ100"],"HL:xyz:BRENTOIL":["Brent crude oil","BZ","Commodities","xyz","BRENTOIL"]});
function rows(step,n,px){const out=[];let t=Math.floor(NOW/step)*step-(n-1)*step;for(let i=0;i<n;i++){out.push([t,px,px+1,px-1,px+.5]);t+=step}return out}
function cap(w){const mk=w.LightweightCharts.createChart;w.__ser=[];w.LightweightCharts.createChart=(el,op)=>{const c=mk(el,op);return new Proxy(c,{get(t,k){const v=t[k];if(typeof k==="string"&&/^add\w*Series$/.test(k))return(...a)=>{const s=v(...a);w.__ser.push({k,s});return s};return v}})}}
const candles=P=>{const L=P.w.__ser.filter(x=>x.k==="addCandlestickSeries").map(x=>x.s.data().filter(b=>b.open!=null)).filter(d=>d.length);const d=L[L.length-1]||[],m=new Map();for(const b of d)m.set(b.time,b);return[...m.values()].sort((a,b)=>a.time-b.time)};
function stub(st){return w=>{cap(w);w.fetch=u=>{u=String(u);st.calls.push(u);const ans=(c,j)=>Promise.resolve({ok:c===200,status:c,json:async()=>j});
  if(st.old){if(/^\/api\/perps\/markets/.test(u))return ans(200,{source:"x",markets:[]});return ans(400,{error:"not a Hyperliquid coin name"})}
  if(u==="/api/perps/markets")return ans(200,{v:2,markets:[],tradeify_missing:[]});
  const m=u.match(/^\/api\/perps\/(chart|live)\?coin=(.+)$/);if(!m)return ans(404,{error:"not found"});
  const D={dec:2,m1:rows(60,200,88),m5:rows(300,200,88),m15:rows(900,200,88),h1:rows(3600,100,88),h4:rows(14400,60,88),d1:rows(86400,40,88)};
  if(m[1]==="chart")return ans(200,Object.assign({v:2,id:"HL:"+decodeURIComponent(m[2])},D));const tails={};for(const t in D)tails[t]=D[t].slice(-3);return ans(200,{v:2,mid:88.5,tails})}}}
(async()=>{
  // reference: the US100 chart from his cTrader files
  const R=await open(HTML,{view:"exec",ls:{sfpExSym:"US100"},before:stub({calls:[]})});await sleep(200);await R.settle();const us100=JSON.stringify(candles(R));R.close();
  {const st={calls:[]};const P=await open(HTML,{view:"exec",ls:{sfpExSym:"HL:xyz:XYZ100",sfpPerps:'["HL:xyz:XYZ100","HL:xyz:BRENTOIL"]',sfpPerpsInfo:INFO},before:stub(st)});await sleep(300);await P.settle();
    const c=candles(P);ok(c.length>100&&JSON.stringify(c)===us100,"A1 the Nasdaq 100 perp shows his cTrader US100 candles",[c.length,JSON.stringify(c).length,us100.length]);
    ok(!st.calls.some(u=>/XYZ100/.test(u)),"A2 the server isn't asked for its candles or live prices",st.calls.filter(u=>/XYZ100/.test(u)));
    await sleep(2200);ok(!st.calls.some(u=>/live\?coin=xyz%3AXYZ100/.test(u)),"A3 no live reads from the server while it is on the chart");
    ok(P.$(".tbas b").textContent==="Nasdaq 100 perp","A4 still named Nasdaq 100 perp",P.$(".tbas b").textContent);
    const row=P.$('#side .pvl [data-exsym="HL:xyz:XYZ100"] .mkp');ok(row&&row.textContent===c[c.length-1].close.toLocaleString("en-US",{minimumFractionDigits:2,maximumFractionDigits:2}),"A5 its PERPS row shows the US100 price",row&&row.textContent);
    ok(P.errs.length===0,"A6 0 page errors",P.errs);P.close()}
  // Brent opened on its own: the M38 Markets card shows it under his oil market, so it is put on the chart directly here
  {const st={calls:[]};const P=await open(HTML,{view:"exec",ls:{sfpExSym:"HL:xyz:BRENTOIL",sfpPerps:'["HL:xyz:BRENTOIL"]',sfpPerpsInfo:INFO},before:stub(st)});await sleep(300);await P.settle();
    ok(st.calls.includes("/api/perps/chart?coin=xyz%3ABRENTOIL")&&candles(P).length===200&&candles(P)[0].open===88,"B1 Brent (no cTrader twin) charts from the server",st.calls.filter(u=>/BRENT/.test(u)));
    ok(P.errs.length===0,"B2 0 page errors",P.errs);P.close()}
  {const st={calls:[]};const P=await open(HTML,{view:"exec",ls:{sfpExSym:"HL:xyz:XYZ100",sfpPerps:'["HL:xyz:XYZ100"]',sfpPerpsInfo:INFO},before:stub(st),
      mutFiles:f=>{for(const k of Object.keys(f))if(/\/NQ_/.test(k))delete f[k]}});await sleep(300);await P.settle();
    ok(st.calls.includes("/api/perps/chart?coin=xyz%3AXYZ100")&&candles(P).length===200,"C1 with his US100 files missing it falls back to the server's candles",[candles(P).length]);
    ok(P.errs.length===0,"C2 0 page errors",P.errs);P.close()}
  {const st={calls:[],old:1};const P=await open(HTML,{view:"exec",ls:{sfpExSym:"HL:xyz:BRENTOIL",sfpPerps:'["HL:xyz:BRENTOIL"]',sfpPerpsInfo:INFO},before:stub(st)});await sleep(300);await P.settle();
    const e=P.$(".exempty");ok(e&&!e.hidden&&/older version\. Run the install command again/.test(e.textContent)&&!/yperliquid/.test(e.textContent),"D1 an older server: the chart says to run the install command again",e&&e.textContent);
    ok(P.errs.length===0,"D2 0 page errors",P.errs);P.close()}
  end()})().catch(e=>{console.error(e);process.exit(1)});

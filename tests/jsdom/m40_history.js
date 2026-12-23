// m40_history.js <candidate.html> <base.html>: M40 (T-54) price history for Replay.
// Updated for M43 (T-57): a market loaded for the Chart tab carries the marker hs (history read), left out of the comparisons.
//  A off the Mac app (no server): no history is asked for and the EURUSD chart is exactly as before M40 (base)
//  B on the Mac app: the stored candles go before the loaded ones (1m, 5m, 15m), 1H and 4H get the older 15m candles, the loaded candles
//    are unchanged, a stored candle newer than the last one is added after it (and widens 1H), Replay can start on a stored candle and step on
//  C a perp: stored candles go before the server's chart answer on every timeframe
//  D the history can't be read (500): the chart is as before M40; 0 page errors throughout
// Candles are made up (the repository is public). Times are New York wall-clock written as UTC seconds, as the server sends them.
"use strict";
const fs=require("fs");const {open,suite,sleep}=require("./lite.js");
const APP=process.argv[2],BASE=process.argv[3];if(!APP||!BASE){console.error("usage: node m40_history.js <candidate.html> <base.html>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8"),MARK="/* Live feed (11 Dec 2026): the JournalExporter cBot writes";
// the build before M40 gets only the data reader the checks use (the same line M40 adds), so its candles can be compared
const BHTML=fs.readFileSync(BASE,"utf8").replace(MARK,"window.__mdHS={data:a=>DK.data[a]||null};"+MARK);const {ok,end}=suite("m40_history");
const MAC="http://127.0.0.1:8765/";
const NOW=Date.UTC(2026,11,15,8,10)/1000;
function walk(step,from,to,px){const out=[];let p=px;for(let t=Math.ceil(from/step)*step;t<=to;t+=step){const d=new Date(t*1000),w=d.getUTCDay(),h=d.getUTCHours();
  if(w===6||(w===5&&h>=17)||(w===0&&h<18)||h===17)continue;const c=+(p*(1+((t/step)%11-5)/4000)).toFixed(5);out.push([t,p,Math.max(p,c)+0.0002,Math.min(p,c)-0.0002,c]);p=c}return out}
const candles=P=>{const L=P.w.__ser.filter(x=>x.k==="addCandlestickSeries").map(x=>x.s.data().filter(b=>b.open!=null)).filter(d=>d.length);const d=L[L.length-1]||[],m=new Map();for(const b of d)m.set(b.time,b);return[...m.values()].sort((a,b)=>a.time-b.time)};
function cap(w){const mk=w.LightweightCharts.createChart;w.__ser=[];w.LightweightCharts.createChart=(el,op)=>{const c=mk(el,op);return new Proxy(c,{get(t,k){const v=t[k];if(typeof k==="string"&&/^add\w*Series$/.test(k))return(...a)=>{const s=v(...a);w.__ser.push({k,s});return s};return v}})}}
function stub(st){return w=>{cap(w);w.fetch=u=>{u=String(u);st.calls.push(u);const ans=(code,j)=>Promise.resolve({ok:code===200,status:code,json:async()=>j,text:async()=>JSON.stringify(j)});
  let m=u.match(/^\/api\/history\?sym=(.+)$/);if(m){const k=decodeURIComponent(m[1]);if(st.fail)return ans(500,{error:"test"});return ans(200,{sym:k,tfs:st.H[k]||{},held:{}})}
  m=u.match(/^\/api\/perps\/chart\?coin=(\w+)$/);if(m)return ans(200,Object.assign({id:"HL:"+m[1],coin:m[1],source:"Hyperliquid"},JSON.parse(JSON.stringify(st.P))));
  if(u==="/api/perps/markets")return ans(200,{markets:[{id:"HL:BTC",coin:"BTC",px:95000,prev:94000,chg:1,vol:9e8,dec:1,lev:20}]});
  if(/^\/api\/perps\/live/.test(u))return ans(503,{error:"test"});return ans(404,{error:"not found"})}}}
const D0=(P,a)=>P.ev("JSON.stringify(__mdHS.data("+JSON.stringify(a)+"))");
async function ready(P,a){for(let i=0;i<80;i++){const v=JSON.parse(D0(P,a));if(v&&v.m15&&v.m15.length&&candles(P).length)return;await sleep(250)}}
const D=D0;
(async()=>{
  const B0=await open(BHTML,{view:"exec",ls:{sfpExSym:"EURUSD",sfpExTf:"m15"},before:stub({calls:[],H:{}})});await ready(B0,"EURUSD");await B0.settle();
  const base=JSON.parse(D(B0,"EURUSD")),bc=JSON.stringify(candles(B0));B0.close();
  ok(base&&base.m15.length>500&&bc.length>1000,"setup: the build before M40 loads EURUSD",base&&base.m15.length);
  // A
  {const st={calls:[],H:{EURUSD:{m15:walk(900,base.m15[0][0]-20*86400,base.m15[0][0]-900,1.08)}}};
    const P=await open(HTML,{view:"exec",ls:{sfpExSym:"EURUSD",sfpExTf:"m15"},before:stub(st)});await ready(P,"EURUSD");await P.settle();
    ok(!st.calls.some(u=>/history/.test(u)),"A1 off the Mac app no history is asked for",st.calls);
    ok(JSON.stringify(candles(P))===bc,"A2 the EURUSD chart's candles are the same as before M40");
    const d=JSON.parse(D(P,"EURUSD"));delete d.at;delete d.hs;const b=Object.assign({},base);delete b.at;delete b.hs;
    ok(JSON.stringify(d)===JSON.stringify(b),"A3 every timeframe's candles are the same as before M40");
    ok(P.errs.length===0,"A4 0 page errors",P.errs);P.close()}
  // B
  const f15=base.m15[0][0],f5=base.m5[0][0],H={m15:walk(900,f15-40*86400,f15+3600,1.07),m5:walk(300,f5-10*86400,f5+3600,1.07),m1:walk(60,NOW-6*86400,NOW-600,1.08)};
  {const st={calls:[],H:{EURUSD:H}};
    const P=await open(HTML,{url:MAC,view:"exec",ls:{sfpExSym:"EURUSD",sfpExTf:"m15"},before:stub(st)});await ready(P,"EURUSD");await P.settle();
    const d=JSON.parse(D(P,"EURUSD")),old15=H.m15.filter(r=>r[0]<f15),old5=H.m5.filter(r=>r[0]<f5);
    ok(st.calls.includes("/api/history?sym=EURUSD"),"B1 the Mac app asks for EURUSD's history",st.calls);
    ok(d.m15.length===base.m15.length+old15.length&&JSON.stringify(d.m15.slice(old15.length))===JSON.stringify(base.m15)&&JSON.stringify(d.m15.slice(0,old15.length))===JSON.stringify(old15),
      "B2 15m: "+old15.length+" stored candles go before the "+base.m15.length+" loaded ones, which are unchanged",[d.m15.length,base.m15.length,old15.length]);
    ok(d.m5.length===base.m5.length+old5.length&&JSON.stringify(d.m5.slice(old5.length))===JSON.stringify(base.m5),"B3 5m: the stored candles go before the loaded ones",[d.m5.length,base.m5.length]);
    ok(JSON.stringify(d.m1)===JSON.stringify(H.m1),"B4 1m: no 1m file, so the stored 1m candles are the chart's 1m",[d.m1.length,H.m1.length]);
    ok(d.h1[0][0]<base.h1[0][0]&&JSON.stringify(d.h1.slice(-base.h1.length))===JSON.stringify(base.h1)&&d.h1.every((r,i)=>!i||r[0]>d.h1[i-1][0]),"B5 1H gets the older hours, the loaded ones unchanged, in time order",[d.h1.length,base.h1.length]);
    ok(d.h4[0][0]<=base.h4[0][0]&&JSON.stringify(d.h4.slice(-base.h4.length))===JSON.stringify(base.h4),"B6 4H: the loaded candles unchanged");
    ok(JSON.stringify(d.d1)===JSON.stringify(base.d1),"B7 D unchanged");
    const c=candles(P);ok(c.length===d.m15.length&&c[0].time===d.m15[0][0],"B8 the 15m chart draws every candle, the stored ones first",[c.length,d.m15.length]);
    // Replay from a stored candle
    const t0=old15[100][0];P.ev("(__mdHS.rp("+t0+"),0)");await P.settle(true);
    let n=candles(P).length;ok(n===101&&candles(P)[100].time===t0,"B9 Replay can start on a stored candle (101 candles shown)",n);
    P.ev("(__mdHS.step(1),__mdHS.step(1),0)");await P.settle(true);ok(candles(P).length===103&&candles(P)[102].time===old15[102][0],"B10 Replay steps forward through stored candles",candles(P).length);
    P.ev("(__mdHS.exit(),0)");await P.settle();ok(candles(P).length===d.m15.length,"B11 leaving Replay shows them all again");
    ok(P.errs.length===0,"B12 0 page errors",P.errs);P.close()}
  {const L=base.m15[base.m15.length-1][0],st={calls:[],H:{EURUSD:{m15:[[L+900,1.1,1.2,1.0,1.15]]}}};
    const P=await open(HTML,{url:MAC,view:"exec",ls:{sfpExSym:"EURUSD",sfpExTf:"m15"},before:stub(st)});await ready(P,"EURUSD");await P.settle();const d=JSON.parse(D(P,"EURUSD"));
    const h=d.h1[d.h1.length-1];
    ok(d.m15[d.m15.length-1][0]===L+900&&d.m15.length===base.m15.length+1,"B13 a stored candle newer than the last loaded one is added after it");
    ok(h[0]===Math.floor((L+900)/3600)*3600&&h[2]>=1.2&&h[4]===1.15,"B14 and 1H follows it, as with the live feed",h);P.close()}
  // C
  {const P0={dec:1,m1:walk(60,NOW-86400,NOW,95000),m5:walk(300,NOW-7*86400,NOW,95000),m15:walk(900,NOW-21*86400,NOW,95000),h1:walk(3600,NOW-60*86400,NOW,95000),h4:walk(14400,NOW-180*86400,NOW,95000),d1:walk(86400,NOW-900*86400,NOW,95000)};
    const HP={};for(const [tf,st,days] of [["m1",60,3],["m5",300,17],["m15",900,50],["h1",3600,200]])HP[tf]=walk(st,NOW-days*86400,NOW-600,94000);
    const st={calls:[],P:P0,H:{"HL:BTC":HP}};
    const P=await open(HTML,{url:MAC,view:"exec",ls:{sfpExSym:"HL:BTC",sfpExTf:"m5"},before:stub(st)});await ready(P,"HL:BTC");await P.settle();const d=JSON.parse(D(P,"HL:BTC"));
    ok(st.calls.includes("/api/history?sym=HL%3ABTC"),"C1 the Mac app asks for the perp's history",st.calls.filter(u=>/history/.test(u)));
    const good=["m1","m5","m15","h1"].every(tf=>{const o=HP[tf].filter(r=>r[0]<P0[tf][0][0]);return d[tf].length===P0[tf].length+o.length&&JSON.stringify(d[tf].slice(o.length))===JSON.stringify(P0[tf])&&o.length>0});
    ok(good,"C2 1m, 5m, 15m and 1H: stored candles before the server's, which are unchanged",["m1","m5","m15","h1"].map(tf=>[d[tf].length,P0[tf].length]));
    ok(JSON.stringify(d.h4)===JSON.stringify(P0.h4)&&JSON.stringify(d.d1)===JSON.stringify(P0.d1),"C3 timeframes with nothing stored are unchanged");
    ok(candles(P).length===d.m5.length,"C4 the 5m chart draws them all",[candles(P).length,d.m5.length]);
    ok(P.errs.length===0,"C5 0 page errors",P.errs);P.close()}
  // D
  {const st={calls:[],H:{},fail:true};const P=await open(HTML,{url:MAC,view:"exec",ls:{sfpExSym:"EURUSD",sfpExTf:"m15"},before:stub(st)});await ready(P,"EURUSD");await P.settle();
    const d=JSON.parse(D(P,"EURUSD"));delete d.at;delete d.hs;const b=Object.assign({},base);delete b.at;delete b.hs;
    ok(st.calls.includes("/api/history?sym=EURUSD")&&JSON.stringify(d)===JSON.stringify(b)&&JSON.stringify(candles(P))===bc,"D1 history not readable: everything as before M40");
    ok(P.errs.length===0,"D2 0 page errors",P.errs);P.close()}
  // E
  {const st={calls:[],H:{NQ:{m15:walk(900,f15-10*86400,f15-900,21000)},"HL:xyz:XYZ100":{m15:walk(900,f15-30*86400,f15-900,25000)}},P:{dec:1,m15:[],h1:[]}};
    const P=await open(HTML,{url:MAC,view:"exec",ls:{sfpExSym:"HL:xyz:XYZ100",sfpExTf:"m15"},before:stub(st)});await ready(P,"HL:xyz:XYZ100");await P.settle();
    const d=JSON.parse(D(P,"HL:xyz:XYZ100")),u=JSON.parse(D(P,"US100"));
    ok(d&&u&&JSON.stringify(d.m15)===JSON.stringify(u.m15),"E1 the Nasdaq 100 perp shows US100's candles",[d&&d.m15.length,u&&u.m15.length]);
    ok(st.calls.includes("/api/history?sym=NQ")&&!st.calls.some(x=>/XYZ100/.test(x)&&/history/.test(x)),"E2 only US100's history is asked for",st.calls.filter(x=>/history/.test(x)));
    ok(u.m15[0][0]===st.H.NQ.m15[0][0],"E3 with US100's stored candles before its files");
    ok(P.errs.length===0,"E4 0 page errors",P.errs);P.close()}
  end()})().catch(e=>{console.error("CRASH",e);process.exit(1)});

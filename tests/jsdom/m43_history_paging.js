// m43_history_paging.js <candidate.html> <base.html>: M43 (T-57) years of history without lag.
//  A only the Chart tab's market reads history; other tabs' markets load exactly as before (base = M42)
//  B a chart opens with the newest 5000 kept candles of a timeframe (forex 1H, 4H and D from the store's own candles)
//  C as the view nears the oldest candle, the next 20000 older ones are read and put in front, until none remain; the loaded ones unchanged
//  D Replay holds the last 30000 candles before its point; a step forward appends (no full redraw) and shows the next candle
//  E a history read that fails leaves the chart as it was; 0 page errors
// Candles are made up (the repository is public). Times are New York wall-clock written as UTC seconds, as the server sends them.
"use strict";
const fs=require("fs");const {open,suite,sleep}=require("./lite.js");
const APP=process.argv[2],BASE=process.argv[3];if(!APP||!BASE){console.error("usage: node m43_history_paging.js <candidate.html> <base.html>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8"),MARK="/* Live feed (11 Dec 2026): the JournalExporter cBot writes";
const BHTML=fs.readFileSync(BASE,"utf8").replace(MARK,"window.__mdHS0={data:a=>DK.data[a]||null};"+MARK);const {ok,end}=suite("m43_history_paging");
const MAC="http://127.0.0.1:8765/",NOW=Date.UTC(2026,11,15,8,10)/1000;
function walk(step,from,to,px){const out=[];let p=px;for(let t=Math.ceil(from/step)*step;t<=to;t+=step){const d=new Date(t*1000),w=d.getUTCDay(),h=d.getUTCHours();
  if(step<86400&&(w===6||(w===5&&h>=17)||(w===0&&h<18)||h===17))continue;const c=+(p*(1+((t/step)%11-5)/4000)).toFixed(5);out.push([t,p,Math.max(p,c)+0.0002,Math.min(p,c)-0.0002,c]);p=c}return out}
function cap(w){const mk=w.LightweightCharts.createChart;w.__ser=[];w.__vr=null;w.__sets=0;w.LightweightCharts.createChart=(el,op)=>{const c=mk(el,op);return new Proxy(c,{get(t,k){const v=t[k];
  if(k==="timeScale")return()=>{const T=v();return new Proxy(T,{get(a,b){return b==="getVisibleLogicalRange"?()=>w.__vr:a[b]}})};
  if(typeof k==="string"&&/^add\w*Series$/.test(k))return(...a)=>{const s=v(...a);if(k==="addCandlestickSeries"){const sd=s.setData;s.setData=d=>{w.__sets++;return sd(d)}}w.__ser.push({k,s});return s};return v}})}}
const candles=P=>{const L=P.w.__ser.filter(x=>x.k==="addCandlestickSeries").map(x=>x.s.data().filter(b=>b.open!=null)).filter(d=>d.length);const d=L[L.length-1]||[],m=new Map();for(const b of d)m.set(b.time,b);return[...m.values()].sort((a,b)=>a.time-b.time)};
/* the server's answers, from full made-up stores; a cursor is a row's time here */
function stub(st){return w=>{cap(w);w.fetch=u=>{u=String(u);st.calls.push(u);const ans=(code,j)=>Promise.resolve({ok:code===200,status:code,json:async()=>j,text:async()=>JSON.stringify(j)});
  let m=u.match(/^\/api\/history\?sym=([^&]+)(?:&tf=(\w+)&before=(\d+))?$/);
  if(m){if(st.fail)return ans(500,{error:"test"});const H=st.H[decodeURIComponent(m[1])]||{};
    if(m[2]){const A=(H[m[2]]||[]).filter(r=>r[0]<+m[3]),R=A.slice(-20000);return ans(200,{rows:R,first:R.length?R[0][0]:null,more:A.length>R.length?R[0][0]:null})}
    const o={sym:m[1],tfs:{},first:{},more:{},filling:false};for(const tf in H){const R=H[tf].slice(-5000);o.tfs[tf]=R;o.first[tf]=R[0][0];o.more[tf]=H[tf].length>5000?R[0][0]:null}return ans(200,o)}
  return ans(404,{error:"not found"})}}}
const D=(P,a,g)=>JSON.parse(P.ev("JSON.stringify("+(g||"__mdHS")+".data("+JSON.stringify(a)+"))"));
async function ready(P,a,g){for(let i=0;i<80;i++){const v=D(P,a,g);if(v&&v.m15&&v.m15.length&&candles(P).length)return;await sleep(250)}}
const strip=d=>{d=Object.assign({},d);delete d.at;delete d.hs;return JSON.stringify(d)};
(async()=>{
  const B0=await open(BHTML,{view:"exec",ls:{sfpExSym:"EURUSD",sfpExTf:"m15"},before:stub({calls:[],H:{}})});await ready(B0,"EURUSD","__mdHS0");await B0.settle();
  const base=D(B0,"EURUSD","__mdHS0"),f15=base.m15[0][0];B0.close();
  const H={m1:walk(60,NOW-60*86400,NOW-600,1.08),m5:walk(300,f15-200*86400,f15+3600,1.07),m15:walk(900,f15-900*86400,f15-900,1.07),
    h1:walk(3600,NOW-3000*86400,NOW-3600,1.06),h4:walk(14400,NOW-4000*86400,NOW-14400,1.05),d1:walk(86400,NOW-9000*86400,NOW-86400,1.04)};
  // A + B
  {const st={calls:[],H:{EURUSD:H,GBPUSD:H}};const P=await open(HTML,{url:MAC,view:"exec",ls:{sfpExSym:"EURUSD",sfpExTf:"m15"},before:stub(st)});await ready(P,"EURUSD");await P.settle();
    const h=st.calls.filter(u=>/history/.test(u));ok(h.length>=1&&h.every(u=>/sym=EURUSD/.test(u)),"A1 only the Chart tab's market (EURUSD) reads history",h);
    const g=D(P,"GBPUSD");ok(!g||!g.hs,"A2 GBPUSD (on the Markets list) is loaded without history");
    const d=D(P,"EURUSD"),o15=H.m15.slice(-5000).filter(r=>r[0]<f15);
    ok(d.m15.length===base.m15.length+o15.length&&JSON.stringify(d.m15.slice(o15.length))===JSON.stringify(base.m15),"B1 15m: the older part of the newest 5000 kept goes before the loaded candles, which are unchanged",[d.m15.length,base.m15.length,o15.length]);
    ok(d.m1.length===5000&&d.m1[4999][0]===H.m1[H.m1.length-1][0],"B2 1m: the newest 5000 kept",d.m1.length);
    ok(d.h1[0][0]===H.h1.slice(-5000)[0][0]&&JSON.stringify(d.h1.slice(-base.h1.length))===JSON.stringify(base.h1),"B3 1H: the store's own older hours before the loaded ones");
    ok(d.d1[0][0]===H.d1.slice(-5000)[0][0]&&JSON.stringify(d.d1.slice(-base.d1.length))===JSON.stringify(base.d1),"B4 D: the store's own older days before the loaded ones",[d.d1.length,base.d1.length]);
    // C: paging on 15m
    const n0=d.m15.length;P.w.__vr={from:100,to:300};let n=n0;for(let i=0;i<40&&n===n0;i++){await sleep(100);n=D(P,"EURUSD").m15.length}
    const d2=D(P,"EURUSD");ok(n===n0+20000&&JSON.stringify(d2.m15.slice(20000))===JSON.stringify(d.m15)&&d2.m15[0][0]===H.m15[H.m15.length-5000-20000][0],"C1 near the oldest candle, the next 20000 older 15m candles go in front",[n0,n]);
    ok(candles(P).length===n,"C2 the chart draws them",candles(P).length);
    P.w.__vr={from:2000,to:2300};await sleep(600);ok(D(P,"EURUSD").m15.length===n,"C3 nothing more is read while the view is far from the oldest candle");
    P.w.__vr={from:0,to:200};for(let i=0;i<60;i++){await sleep(100);if(D(P,"EURUSD").m15.length===H.m15.length+base.m15.length-H.m15.filter(r=>r[0]>=f15).length)break}
    const all=D(P,"EURUSD").m15;ok(all[0][0]===H.m15[0][0],"C4 paging goes on to the oldest kept candle",[all.length,H.m15.length]);
    const calls=st.calls.length;await sleep(800);ok(st.calls.length===calls,"C5 then it stops asking",st.calls.slice(calls));
    ok(P.errs.length===0,"C6 0 page errors",P.errs);P.close()}
  // D: Replay on 1m with more than 30000 candles
  {const big={m1:walk(60,NOW-90*86400,NOW-600,1.08)},st={calls:[],H:{EURUSD:Object.assign({},H,big)}};
    const P=await open(HTML,{url:MAC,view:"exec",ls:{sfpExSym:"EURUSD",sfpExTf:"m1"},before:stub(st)});await ready(P,"EURUSD");await P.settle();
    P.w.__vr={from:0,to:200};for(let i=0;i<80&&D(P,"EURUSD").m1.length<45000;i++)await sleep(100);P.w.__vr=null;await P.settle();
    const m1=D(P,"EURUSD").m1;ok(m1.length>=45000,"D1 1m paged to more than 30000 candles",m1.length);
    const t0=m1[m1.length-200][0];P.ev("(__mdHS.rp("+t0+"),0)");await P.settle(true);let c=candles(P);
    ok(c.length===30000&&c[c.length-1].time===t0,"D2 Replay holds the last 30000 candles before its point",[c.length]);
    const s0=P.w.__sets;P.ev("(__mdHS.step(1),__mdHS.step(1),__mdHS.step(1),0)");await P.settle(true);c=candles(P);
    ok(P.w.__sets===s0&&c.length===30003&&c[c.length-1].time===m1[m1.length-197][0],"D3 three steps forward append three candles, with no full redraw",[P.w.__sets-s0,c.length]);
    P.ev("(__mdHS.step(-1),0)");await P.settle(true);ok(candles(P).length===30002,"D4 a step back removes one");
    P.ev("(__mdHS.exit(),0)");await P.settle();ok(candles(P).length===m1.length,"D5 leaving Replay shows every candle again",[candles(P).length,m1.length]);
    ok(P.errs.length===0,"D6 0 page errors",P.errs);P.close()}
  // E
  {const st={calls:[],H:{},fail:true};const P=await open(HTML,{url:MAC,view:"exec",ls:{sfpExSym:"EURUSD",sfpExTf:"m15"},before:stub(st)});await ready(P,"EURUSD");await P.settle();
    ok(st.calls.some(u=>/history/.test(u))&&strip(D(P,"EURUSD"))===strip(base),"E1 history not readable: the candles are as before");
    ok(P.errs.length===0,"E2 0 page errors",P.errs);P.close()}
  end()})().catch(e=>{console.error("CRASH",e);process.exit(1)});

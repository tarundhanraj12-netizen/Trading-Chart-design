// cl2_history.js <candidate.html>: CL2 price history on the cloud server.
// The page is built by local-app/build_local.py with local-app/shim.js, as the server's copy is, and opened at three addresses:
//  A 127.0.0.1 (the Mac)  B an sslip.io https address (the cloud server, behind Caddy): the history is read
//  C the page without the shim at an artifact address, and the built page as file://: no history
//  D the price files stop long before the store's newest pages start: older pages are read until they meet (1m, 5m, 15m)
// Candles are made up (the repository is public). Times are New York wall-clock written as UTC seconds.
"use strict";
const fs=require("fs"),os=require("os"),path=require("path"),cp=require("child_process");
const {open,suite,sleep,FIX}=require("./lite.js");const prices=require("./prices.js");
const APP=process.argv[2];if(!APP){console.error("usage: node cl2_history.js <candidate.html>");process.exit(2)}
const ROOT=path.join(__dirname,"..",".."),RAW=fs.readFileSync(APP,"utf8");
const tmp=fs.mkdtempSync(path.join(os.tmpdir(),"cl2-")),out=path.join(tmp,"index.html");
cp.execFileSync("python3",["-I",path.join(ROOT,"local-app","build_local.py"),APP,path.join(ROOT,"local-app","shim.js"),out]);
const BUILT=fs.readFileSync(out,"utf8").replace('<script src="lwc.js"></script>',"");fs.rmSync(tmp,{recursive:true,force:true});
const {ok,end}=suite("cl2_history");
const DIR="~/TradingCharts/data_live",NOW=Date.parse(FIX.now);
const FILES=Object.assign({},prices.files(DIR));
FILES["~/TradingCharts/forexfactory_calendar_ET.csv"]=FIX.calendarHeader+"\n"+FIX.calendar.join("\n")+"\n";
function server(st){return w=>{w.fetch=(u,o)=>{u=String(u);st.calls.push(u);const b=o&&o.body?JSON.parse(o.body):{};
  const ans=(code,j)=>Promise.resolve({ok:code===200,status:code,json:async()=>JSON.parse(JSON.stringify(j)),text:async()=>JSON.stringify(j)});
  if(u==="/api/data")return ans(200,FIX.db);
  if(u==="/api/fs/readFile"){const v=FILES[b.path];return typeof v==="string"?ans(200,{data:v}):ans(404,{error:"not found"})}
  if(u==="/api/fs/exists")return ans(200,{exists:b.path in FILES});
  if(/^\/api\/(set|delete|fs\/)/.test(u))return ans(200,{});
  if(u.startsWith("/api/history?")){const q=new URLSearchParams(u.split("?")[1]),H=st.H[q.get("sym")]||{},tf=q.get("tf"),P=st.page;
    if(tf){const L=(H[tf]||[]).filter(r=>r[0]<+q.get("before")),rows=L.slice(-P),f=rows.length?rows[0][0]:null;return ans(200,{rows,first:f,more:L.length>P?f:null})}
    const j={tfs:{},first:{},more:{},filling:false};for(const k in H){const rows=H[k].slice(-P);j.tfs[k]=rows;j.first[k]=rows[0][0];j.more[k]=H[k].length>P?rows[0][0]:null}return ans(200,j)}
  return ans(404,{error:"not found"})}}}
const data=(P,a)=>JSON.parse(P.ev("JSON.stringify(__mdHS.data("+JSON.stringify(a)+"))"));
async function load(url,st,html){const P=await open(html||BUILT,{url,view:"exec",ls:{sfpExSym:"EURUSD",sfpExTf:"m15"},before:server(st)});
  for(let i=0;i<80;i++){const v=data(P,"EURUSD");if(v&&v.m15&&v.m15.length)break;await sleep(250)}await P.settle();return P}
const hist=st=>st.calls.filter(u=>u.startsWith("/api/history"));
(async()=>{
  // the files alone
  const P0=await load("https://app.local/index.html",{calls:[],H:{},page:5000});const base=data(P0,"EURUSD");
  const first=base.m15[0][0],last={m15:base.m15[base.m15.length-1][0],m5:base.m5[base.m5.length-1][0]};P0.close();
  ok(base.m15.length>500&&base.m5.length>=300,"setup: EURUSD loads from the files",[base.m15.length,base.m5.length]);
  const run=(step,from,n)=>Array.from({length:n},(_,i)=>{const t=from+i*step;return[t,1.1,1.101,1.099,1.1]});
  const older={m15:run(900,first-200*900,200)};
  // A, B
  for(const [name,url] of [["A 127.0.0.1","http://127.0.0.1:8765/"],["B the cloud address (https, sslip.io)","https://desk.203-0-113-7.sslip.io/"]]){
    const st={calls:[],H:{EURUSD:older},page:5000},P=await load(url,st);const d=data(P,"EURUSD");
    ok(P.ev("window.SFP_LOCAL===true&&hsOn()")===true,name+": the served page reads history");
    ok(hist(st).includes("/api/history?sym=EURUSD"),name+": it asks for EURUSD's history",hist(st));
    ok(d.m15.length===base.m15.length+200&&d.m15[0][0]===older.m15[0][0],name+": the kept candles go before the files'",[d.m15.length,base.m15.length]);
    ok(P.errs.length===0,name+": 0 page errors",P.errs);P.close()}
  // C
  for(const [name,url,html] of [["C the Claude artifact","https://claude.ai/artifact/x",RAW],["C file://","file:///Users/x/index.html",BUILT]]){
    const st={calls:[],H:{EURUSD:older},page:5000};let P;
    if(name==="C file://"){
      // jsdom gives a file: page no localStorage, so only the check itself is run there
      const {JSDOM}=require("jsdom");const src=RAW.match(/^function hsOn\(\).*$/m)[0];
      const w=new JSDOM("<p>",{url,runScripts:"outside-only"}).window;w.SFP_LOCAL=true;ok(w.eval(src+";hsOn()")===false,name+": no history, even with the shim");w.close();continue}
    P=await open(html,{url,view:"exec",ls:{sfpExSym:"EURUSD",sfpExTf:"m15"},before:server(st)});
    for(let i=0;i<80;i++){const v=data(P,"EURUSD");if(v&&v.m15&&v.m15.length)break;await sleep(250)}await P.settle();
    ok(P.ev("hsOn()")===false&&!hist(st).length,name+": no history is asked for",hist(st));ok(data(P,"EURUSD").m15.length===base.m15.length,name+": the files' candles only");P.close()}
  // D: the store goes on after the files for more candles than one page holds
  {const page=300,H={m15:run(900,first-100*900,(last.m15-first)/900+100+1000),m5:run(300,last.m5-600*300,1600),m1:run(60,NOW/1000-1000*60,900)};
    const st={calls:[],H:{EURUSD:H},page},P=await load("https://desk.203-0-113-7.sslip.io/",st);const d=data(P,"EURUSD");
    for(const tf of ["m15","m5"]){const want=H[tf].filter(r=>r[0]>last[tf]).map(r=>r[0]),got=d[tf].filter(r=>r[0]>last[tf]&&r[0]<=H[tf][H[tf].length-1][0]).map(r=>r[0]);
      ok(want.length>page&&JSON.stringify(got)===JSON.stringify(want),"D "+tf+": every kept candle after the files is there, no hole ("+want.length+", pages of "+page+")",[got.length,want.length])}
    ok(hist(st).some(u=>/tf=m15&before=/.test(u))&&hist(st).some(u=>/tf=m5&before=/.test(u)),"D older pages were read to meet the files",hist(st));
    ok(!hist(st).some(u=>/tf=m1&/.test(u)),"D with no 1m file, 1m is paged only as the chart scrolls",hist(st));
    ok(d.m15.every((r,i)=>!i||r[0]>d.m15[i-1][0]),"D 15m is in time order");
    ok(P.errs.length===0,"D 0 page errors",P.errs);P.close()}
  end()})().catch(e=>{console.error("CRASH",e);process.exit(1)});

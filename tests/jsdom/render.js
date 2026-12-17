// render.js <app.html> <outdir>
// Loads the single-file app in jsdom with a fixed clock, stubbed chart library and an in-memory window.claude,
// renders each view on a fresh page and writes main/sidebar HTML per view plus errors.json.
"use strict";
const fs=require("fs"),path=require("path");
const {JSDOM,VirtualConsole}=require("jsdom");
const prices=require("./prices.js");
const APP=process.argv[2],OUT=process.argv[3];
if(!APP||!OUT){console.error("usage: node render.js <app.html> <outdir>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8");
const FIX=JSON.parse(fs.readFileSync(path.join(__dirname,"fixture.json"),"utf8"));
const NOW=Date.parse(FIX.now);
fs.mkdirSync(OUT,{recursive:true});
// the views to render: the top bar's tabs (MD_TABS) in this order; M10d (T-23) removed "charts" and "desk", so a build without them renders 7
const ALL_VIEWS=["plan","charts","cal","study","exec","desk","week","review","insights"];
const VIEWS=(()=>{const m=/const MD_TABS=(\[\[[^;]*\]\]);/.exec(HTML);if(!m)return ALL_VIEWS;let T;try{T=JSON.parse(m[1]).map(t=>t[0])}catch(e){return ALL_VIEWS}return ALL_VIEWS.filter(v=>T.includes(v))})();
const PNG="iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==";
const PRICE_FILES=prices.files("~/TradingCharts/data_live");

function makeFiles(){const f=Object.assign({},PRICE_FILES);
  f["~/TradingCharts/forexfactory_calendar_ET.csv"]=FIX.calendarHeader+"\n"+FIX.calendar.join("\n")+"\n";
  f["~/TradingCharts/earnings_calendar_ET.csv"]=FIX.earningsHeader+"\n"+FIX.earnings.join("\n")+"\n";
  const ws="2026-12-14";for(const a of FIX.packAssets){
    f["~/SFP Journal/2026/M2026-12/"+a+"-monthly.png"]={b64:PNG};
    for(const n of ["chartpack-1-bias.png","chartpack-2-exec-1H.png","chartpack-3-exec-4H.png"])f["~/SFP Journal/2026/W"+ws+"/"+a+"/"+n]={b64:PNG}}
  return f}

function makeClaude(win,log){
  const clone=v=>v===undefined?undefined:JSON.parse(JSON.stringify(v));
  const store=clone(FIX.db),subs=[],files=makeFiles(),dirs=new Set();
  const later=f=>Promise.resolve().then(f);
  const fire=()=>subs.slice().forEach(f=>{try{f()}catch(e){log("db-callback",e)}});
  const colDocs=c=>Object.keys(store).filter(k=>k.slice(0,k.indexOf("/"))===c).sort().map(k=>({id:k.slice(k.indexOf("/")+1),exists:true,data:()=>clone(store[k])}));
  const sub=f=>{later(()=>{subs.push(f);f()});return()=>{const i=subs.indexOf(f);if(i>=0)subs.splice(i,1)}};
  const db={doc:p=>({onSnapshot:(cb)=>sub(()=>cb({id:p.split("/")[1],exists:p in store,data:()=>clone(store[p])})),
      get:()=>later(()=>({id:p.split("/")[1],exists:p in store,data:()=>clone(store[p])})),
      set:v=>later(()=>{store[p]=clone(v);fire()}),
      update:v=>later(()=>{store[p]=Object.assign(store[p]||{},clone(v));fire()}),
      delete:()=>later(()=>{delete store[p];fire()})}),
    collection:c=>({onSnapshot:(cb)=>sub(()=>cb({docs:colDocs(c),size:colDocs(c).length}))})};
  const nf=p=>{const e=new win.Error("not_found: "+p);e.code="not_found";return e};
  const desktop={fs:{
      readFile:(p,enc)=>later(()=>{const v=files[p];if(v===undefined)throw nf(p);if(typeof v==="string")return enc==="base64"?Buffer.from(v).toString("base64"):v;return enc==="base64"?v.b64:Buffer.from(v.b64,"base64").toString("latin1")}),
      writeFile:(p,data)=>later(()=>{files[p]=typeof data==="string"?data:{b64:Buffer.from(data).toString("base64")}}),
      exists:p=>later(()=>p in files||dirs.has(p)),
      mkdir:p=>later(()=>{dirs.add(p)})},
    permissions:{state:async()=>"granted",request:async()=>({"full-access":"granted"})},
    app:{dock:{setIcon:async()=>{}}},window:{setOptions:async()=>{}}};
  return {use:n=>Promise.resolve(n==="db"?db:n==="desktop"?desktop:null),_store:store,_files:files};
}

function chartStub(){
  const noop=()=>{};
  const proxy=(base)=>new Proxy(base,{get(t,k){if(k in t)return t[k];if(typeof k==="symbol")return undefined;return noop}});
  const series=()=>{let data=[];const s=proxy({setData:d=>{data=d||[]},update:b=>{data.push(b)},data:()=>data,dataByIndex:()=>null,applyOptions:noop,options:()=>({}),
    createPriceLine:o=>proxy({applyOptions:noop,options:()=>o||{}}),removePriceLine:noop,coordinateToPrice:()=>null,priceToCoordinate:()=>null,
    barsInLogicalRange:()=>null,priceScale:()=>proxy({applyOptions:noop,options:()=>({autoScale:true}),width:()=>60}),setMarkers:noop,markers:()=>[]});return s};
  const ts=()=>proxy({fitContent:noop,setVisibleLogicalRange:noop,getVisibleLogicalRange:()=>null,setVisibleRange:noop,getVisibleRange:()=>null,
    coordinateToLogical:()=>null,logicalToCoordinate:()=>null,timeToCoordinate:()=>null,coordinateToTime:()=>null,scrollToPosition:noop,scrollToRealTime:noop,
    scrollPosition:()=>0,applyOptions:noop,options:()=>({barSpacing:6,rightOffset:4}),width:()=>800,height:()=>28,
    subscribeVisibleLogicalRangeChange:noop,unsubscribeVisibleLogicalRangeChange:noop,subscribeVisibleTimeRangeChange:noop,unsubscribeVisibleTimeRangeChange:noop,subscribeSizeChange:noop,unsubscribeSizeChange:noop});
  const createChart=(el,opts)=>{const T=ts(),PS=proxy({applyOptions:noop,options:()=>({autoScale:true}),width:()=>60});
    return proxy({addCandlestickSeries:series,addLineSeries:series,addHistogramSeries:series,addAreaSeries:series,addBarSeries:series,addBaselineSeries:series,removeSeries:noop,
      timeScale:()=>T,priceScale:()=>PS,applyOptions:noop,options:()=>Object.assign({layout:{textColor:"#ccc",background:{color:"transparent"}}},opts||{}),
      resize:noop,remove:noop,paneSize:()=>({width:800,height:400}),chartElement:()=>el,takeScreenshot:()=>null,
      subscribeCrosshairMove:noop,unsubscribeCrosshairMove:noop,subscribeClick:noop,unsubscribeClick:noop,subscribeDblClick:noop,unsubscribeDblClick:noop,
      setCrosshairPosition:noop,clearCrosshairPosition:noop,autoSizeActive:()=>true})};
  return {createChart,CrosshairMode:{Normal:0,Magnet:1},LineStyle:{Solid:0,Dotted:1,Dashed:2},PriceScaleMode:{Normal:0},ColorType:{Solid:"solid"},version:()=>"stub"};
}

function rngSeed(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return((t^t>>>14)>>>0)/4294967296}}

const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let CUR=null; // error sink of the page being rendered
process.on("unhandledRejection",e=>{if(CUR)CUR("unhandledrejection",e)});
process.on("uncaughtException",e=>{if(CUR)CUR("uncaught",e)});

async function page(view,label,actions,opt){opt=opt||{};
  const errs=[];const log=(kind,e)=>{const m=e&&e.message?e.message:String(e);const st=e&&e.stack?String(e.stack).split("\n").slice(0,3).join(" | "):"";const msg=m.slice(0,300),ex=errs.find(x=>x.kind===kind&&x.msg===msg);if(ex){ex.count++;return}errs.push({kind,msg,at:st.slice(0,400),count:1})};
  CUR=log;
  const vc=new VirtualConsole();
  vc.on("jsdomError",e=>log(e&&e.type==="css-parsing"?"jsdomError(css)":"jsdomError",e&&e.detail&&e.detail.message?e.detail:e));
  vc.on("error",(...a)=>log("console.error",a.map(x=>x&&x.message?x.message:String(x)).join(" ")));
  let rafN=0;const RAF_CAP=200;
  const dom=new JSDOM(HTML,{url:"https://app.local/market-desk.html",runScripts:"dangerously",pretendToBeVisual:true,virtualConsole:vc,
    beforeParse(w){
      // fixed clock: 2026-12-15 08:10 New York (13:10Z)
      const RD=w.Date;function FD(...a){if(!new.target)return new RD(NOW).toString();return a.length?new RD(...a):new RD(NOW)}
      FD.prototype=RD.prototype;FD.now=()=>NOW;FD.UTC=RD.UTC;FD.parse=RD.parse;w.Date=FD;
      let pn=0;w.performance.now=()=>(pn+=16);
      const R=rngSeed(12345);w.Math.random=R;
      w.localStorage.clear();w.localStorage.setItem("sfpView",view);for(const k in (opt.ls||{}))w.localStorage.setItem(k,opt.ls[k]);
      /* M22 (T-31): a closed calendar fold collapses the left column off the Chart and Week tabs; renders open it so the column is as wide as before (MD_M22=strict: not) */
      if(process.env.MD_M22!=="strict"&&view!=="exec"&&!(opt.ls&&"sfpSideCal" in opt.ls))w.localStorage.setItem("sfpSideCal","1");
      if(opt.vw)Object.defineProperty(w,"innerWidth",{value:opt.vw,configurable:true});
      w.LightweightCharts=chartStub();
      w.fetch=()=>Promise.resolve({ok:false,status:404,json:async()=>({}),text:async()=>""});
      w.XMLHttpRequest=function(){throw new Error("network blocked in harness")};
      w.ResizeObserver=class{observe(){}unobserve(){}disconnect(){}};
      w.IntersectionObserver=class{observe(){}unobserve(){}disconnect(){}takeRecords(){return[]}};
      w.matchMedia=q=>({matches:false,media:q,onchange:null,addEventListener(){},removeEventListener(){},addListener(){},removeListener(){},dispatchEvent(){return false}});
      w.Element.prototype.scrollIntoView=function(){};
      w.requestAnimationFrame=cb=>{const id=++rafN;if(id>RAF_CAP)return id;return w.setTimeout(()=>cb(NOW),16)};
      w.cancelAnimationFrame=id=>{};
      const ctx=new Proxy({measureText:t=>({width:String(t).length*6,actualBoundingBoxAscent:8,actualBoundingBoxDescent:2}),createLinearGradient:()=>({addColorStop(){}}),
        createRadialGradient:()=>({addColorStop(){}}),getImageData:()=>({data:new Uint8ClampedArray(4)}),createPattern:()=>null,getLineDash:()=>[],isPointInPath:()=>false},
        {get(t,k){if(k in t)return t[k];if(k==="canvas")return undefined;return()=>{}},set(){return true}});
      w.HTMLCanvasElement.prototype.getContext=function(){return ctx};
      w.HTMLCanvasElement.prototype.toDataURL=function(){return"data:image/png;base64,"+PNG};
      if(!w.CSS)w.CSS={};if(!w.CSS.escape)w.CSS.escape=s=>String(s).replace(/[^a-zA-Z0-9_ -￿-]/g,c=>"\\"+c);
      if(!w.CSS.supports)w.CSS.supports=()=>false;
      w.URL.createObjectURL=()=>"blob:harness/1";w.URL.revokeObjectURL=()=>{};
      w.HTMLMediaElement&&(w.HTMLMediaElement.prototype.play=()=>Promise.resolve());
      w.scrollTo=()=>{};w.HTMLElement.prototype.scrollTo=function(){};
      w.claude=makeClaude(w,log);
    }});
  const w=dom.window,d=w.document;
  const snap=()=>{const m=d.getElementById("main"),s=d.getElementById("side"),st=d.getElementById("studyEl"),dk=d.getElementById("dk");
    return {main:m?m.innerHTML:"",side:s?s.innerHTML:"",study:st?st.innerHTML:"",dk:dk?dk.innerHTML:""}};
  const settle=async()=>{const t0=Date.now();let last=JSON.stringify(snap()),stable=Date.now();
    while(Date.now()-t0<15000){await sleep(100);const cur=JSON.stringify(snap());if(cur!==last){last=cur;stable=Date.now()}else if(Date.now()-stable>=1000)return true}
    log("harness","settle timeout (content kept changing for 15s)");return false};
  await settle();
  const results=[[label,snap()]];
  for(const [lab,sel] of actions||[]){let el;const mm=/^__nth:(\d+):(.*)$/.exec(sel);if(mm)el=d.querySelectorAll(mm[2])[+mm[1]];else el=d.querySelector(sel);if(!el){log("harness","action target not found: "+sel);continue}el.click();await settle();results.push([lab,snap()])}
  CUR=null;
  w.close();
  return {results,errs};
}

(async()=>{
  const errors={};
  // extra snapshots: "__nth:N:<sel>" clicks the N-th (0-based) match of <sel>
  const ACTS={plan:[["plan.wsel-2nd","__nth:1:[data-wsel]"]],cal:[["cal.asset-EURUSD",'[data-cx="asset"][data-a="EURUSD"]']],charts:[["charts.chsym-2nd","__nth:1:[data-chsym]"]]};
  // extra pages with their own window width and saved settings: the Calendar at 1920 with both side columns open, EURUSD chosen, Claude hidden (M10c)
  const PAGES={cal:[["cal.open-EURUSD",{vw:1920,ls:{mdCalUi:'{"lc":true,"rc":true}',sfpAiHide:"1",sfpCal:'{"asset":"EURUSD","imp":{"High":1,"Medium":1,"Low":0,"Holiday":1,"Earn":1}}'}}]]};
  for(const v of VIEWS){
    const r=await page(v,v,ACTS[v]||[]);
    for(const [lab,o] of PAGES[v]||[]){const x=await page(v,lab,[],o);r.results.push(...x.results);r.errs.push(...x.errs)}
    for(const [lab,s] of r.results){
      fs.writeFileSync(path.join(OUT,lab+".main.html"),s.main);
      fs.writeFileSync(path.join(OUT,lab+".side.html"),s.side);
      if(v==="study")fs.writeFileSync(path.join(OUT,lab+".studyEl.html"),s.study);
      if(v==="desk")fs.writeFileSync(path.join(OUT,lab+".dk.html"),s.dk);
    }
    errors[v]=r.errs;
    console.log(v.padEnd(9),"errors:",String(r.errs.length).padEnd(3),r.results.map(([l,s])=>l+"="+s.main.length+"b").join(" "));
  }
  fs.writeFileSync(path.join(OUT,"errors.json"),JSON.stringify(errors,null,1));
  process.exit(0);
})().catch(e=>{console.error(e);process.exit(1)});

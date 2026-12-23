/* ---------- MARKET DESK M35 (T-49): Hyperliquid perps beside the cTrader markets ----------
   A perp's id is "HL:" + its coin ("HL:BTC"). Its candles come from the Mac app's server (/api/perps/..., marketdata/hyperliquid.py),
   never from the cTrader files, and fill the same cache (DK.data) in the same shape, so the chart, drawings, positions and overlays treat
   it like any market. Forex markets, their files and the cTrader live feed are untouched: every change here is behind pvIs(). */
var PV={list:null,by:{},at:0,busy:false,err:"",q:"",open:false,mid:{},liveBusy:false};
function pvIs(a){return typeof a==="string"&&a.indexOf("HL:")===0}
function pvCoin(a){return String(a).slice(3)}
function pvName(a){return pvCoin(a)+"-PERP"}
function pvPins(){try{const v=JSON.parse(localStorage.getItem("sfpPerps")||"null");if(Array.isArray(v))return v.filter(pvIs).slice(0,30)}catch(e){}return["HL:BTC","HL:ETH","HL:SOL"]}
function pvSetPins(L){try{localStorage.setItem("sfpPerps",JSON.stringify(L))}catch(e){}}
async function pvGet(u){const r=await fetch(u,{cache:"no-store"});const j=await r.json().catch(()=>({}));if(!r.ok)throw new Error(j.error||("HTTP "+r.status));return j}
/* every timeframe at once, from the server's memory (it re-reads Hyperliquid's latest candles at most every 20 s) */
async function pvLoad(sym){let j;try{j=await pvGet("/api/perps/chart?coin="+encodeURIComponent(pvCoin(sym)))}catch(e){PV.err=e.message||String(e);throw e}
  const D={dec:j.dec!=null?j.dec:2,m1:j.m1||[],m5:j.m5&&j.m5.length?j.m5:null,m15:j.m15||[],h1:j.h1||[],h4:j.h4||[],d1:j.d1||[],perp:1};
  if(!D.m15.length&&!D.h1.length){PV.err="Hyperliquid has no candles for "+pvName(sym);throw new Error(PV.err)}
  PV.err="";D.at=Date.now();DK.data[sym]=D;return D}
async function pvMarkets(force){if(PV.busy||(!force&&PV.list&&Date.now()-PV.at<30000))return PV.list;PV.busy=true;
  try{const j=await pvGet("/api/perps/markets");PV.list=j.markets||[];PV.by={};for(const m of PV.list)PV.by[m.id]=m;PV.at=Date.now();PV.lerr=""}
  catch(e){PV.lerr=e.message||String(e);PV.at=Date.now()}finally{PV.busy=false}return PV.list}
/* a markets row (same shape as mdWlRow): the latest mid while the chart is open, else the list's mid; change = against 24 h ago */
function pvRow(a){const m=PV.by[a],D=DK.data[a],L=D&&D.m15&&D.m15[D.m15.length-1];let p=PV.mid[a]||(m&&m.px)||(L?L[4]:null);const prev=m&&m.prev;
  const dec=D&&D.dec!=null?D.dec:m&&m.dec!=null?m.dec:2,c=p&&prev?(p-prev)/prev*100:null;
  const ps=p==null||!isFinite(p)?"\u2014":p.toLocaleString("en-US",{minimumFractionDigits:dec,maximumFractionDigits:dec}),cs=c==null||!isFinite(c)?"":(c<0?"\u2212":"+")+Math.abs(c).toFixed(2)+"%";
  return{a,p,c,bias:"",ps,cs,cc:c==null||!isFinite(c)?"":c<0?"dn":"up",tip:pvName(a)+"  "+ps+(cs?"  "+cs+" in 24 h":"")+" \u00b7 Hyperliquid"}}
function pvIcon(a,px){const t=pvCoin(a).replace(/^k(?=[A-Z])/,"");return'<span class="mkbg pvbg" aria-hidden="true" style="width:'+px+'px;height:'+px+'px;font-size:'+Math.max(7,Math.round(px*.44))+'px">'+esc(t.slice(0,2))+'</span>'}
function pvShown(){const L=pvPins();if(pvIs(EX.sym)&&L.indexOf(EX.sym)<0)L.push(EX.sym);return L}
function pvRowsHtml(){return pvShown().map(a=>{const r=pvRow(a),on=a===EX.sym;
  return'<button type="button" class="mkr'+(on?" on":"")+'" data-exsym="'+esc(a)+'" data-mk="'+esc(a)+'" title="'+esc(r.tip)+'" aria-label="'+esc(r.tip)+'"'+(on?' aria-current="true"':"")+'>'+pvIcon(a,16)+
    '<span class="mkn">'+esc(pvName(a))+'</span><span class="mkp'+(r.p==null?" na":"")+'">'+esc(r.ps)+'</span><span class="mkq '+r.cc+'">'+esc(r.cs)+'</span></button>'}).join("")}
function pvPickList(){if(!PV.list)return'<p class="pvnote">'+(PV.lerr?"Couldn\u2019t load the perps list: "+esc(PV.lerr):"Loading Hyperliquid\u2019s perps\u2026")+'</p>';
  const q=PV.q.trim().toUpperCase(),pins=pvPins(),L=PV.list.filter(m=>!q||m.coin.toUpperCase().indexOf(q)>=0);
  if(!L.length)return'<p class="pvnote">No perp matches \u201c'+esc(PV.q)+'\u201d</p>';
  return L.map(m=>{const r=pvRow(m.id),pin=pins.indexOf(m.id)>=0;
    return'<div class="pvi" role="listitem"><button type="button" class="mkr'+(m.id===EX.sym?" on":"")+'" data-exsym="'+esc(m.id)+'" data-pvx="1" title="Open '+esc(pvName(m.id))+' on the chart">'+pvIcon(m.id,16)+
      '<span class="mkn">'+esc(m.coin)+'</span><span class="mkp'+(r.p==null?" na":"")+'">'+esc(r.ps)+'</span><span class="mkq '+r.cc+'">'+esc(r.cs)+'</span></button>'+
      '<button type="button" class="pvs" data-pvpin="'+esc(m.id)+'" aria-pressed="'+pin+'" title="'+(pin?"Remove from":"Keep in")+' your perps list" aria-label="'+(pin?"Remove ":"Keep ")+esc(pvName(m.id))+(pin?" from":" in")+' your perps list">'+(pin?"\u2605":"\u2606")+'</button></div>'}).join("")}
/* the PERPS section under MARKETS: your list (plus the perp on the chart), and All perps to find any of Hyperliquid's */
function pvSec(){const n=PV.list?PV.list.length:0;if(!PV.at&&!PV.busy)setTimeout(()=>pvMarkets().then(()=>{mdWlLive();if(PV.open)pvListUi()}),0);
  return'<div class="mkh pvh"><span>PERPS \u00b7 HYPERLIQUID</span><button type="button" class="pvall" data-pvpick="1" aria-expanded="'+PV.open+'">'+(PV.open?"Done":"All perps")+'</button></div>'+
    (PV.open?'<div class="pvpk" role="group" aria-label="All Hyperliquid perps"><input type="search" class="pvq" data-pvq="1" placeholder="'+(n?"Find one of "+n+" perps":"Find a perp")+'" aria-label="Find a perp" value="'+esc(PV.q)+'" autocomplete="off" spellcheck="false"><div class="pvls" role="list">'+pvPickList()+'</div></div>':"")+
    '<div class="mkl pvl">'+pvRowsHtml()+'</div>'}
function pvStrip(){const L=pvShown();if(!L.length)return"";
  return'<div class="lsmk pvst" role="group" aria-label="Perps">'+L.map(a=>{const r=pvRow(a),on=a===EX.sym;
    return'<button type="button" class="lsm'+(on?" on":"")+'" data-exsym="'+esc(a)+'" data-mk="'+esc(a)+'" title="'+esc(r.tip)+'" aria-label="'+esc(r.tip)+'"'+(on?' aria-current="true"':"")+'>'+pvIcon(a,16)+'<span class="lsc">'+esc(pvCoin(a).slice(0,5))+'</span></button>'}).join("")+'</div>'}
function pvPick(){PV.open=!PV.open;if(PV.open){PV.q="";pvMarkets().then(()=>{if(S.view==="exec"&&PV.open)pvListUi()})}render();if(PV.open){const i=document.querySelector("[data-pvq]");if(i)try{i.focus()}catch(e){}}}
function pvPin(a){const L=pvPins(),i=L.indexOf(a);if(i>=0)L.splice(i,1);else L.push(a);pvSetPins(L);
  const b=document.querySelector('[data-pvpin="'+a.replace(/"/g,"")+'"]');if(b){const on=i<0;b.setAttribute("aria-pressed",on);b.textContent=on?"\u2605":"\u2606"}
  const l=document.querySelector("#side .pvl");if(l)l.innerHTML=pvRowsHtml()}
function pvListUi(){const el=document.querySelector("#side .pvls");if(el)el.innerHTML=pvPickList();const i=document.querySelector("[data-pvq]");if(i&&PV.list)i.placeholder="Find one of "+PV.list.length+" perps"}
document.addEventListener("input",e=>{const t=e.target;if(t&&t.matches&&t.matches("[data-pvq]")){PV.q=t.value;pvListUi()}});
document.addEventListener("keydown",e=>{if(e.key==="Escape"&&PV.open&&e.target&&e.target.matches&&e.target.matches("[data-pvq]")){PV.open=false;render()}});
function pvNoData(a){return"<b>No Hyperliquid prices for "+esc(pvName(a))+"</b><span>"+(PV.err?esc(PV.err)+". ":"")+"Perps are read through Market Desk on your Mac (its server). Check the internet connection; if it keeps saying this, run the install command again. The chart tries again in a minute.</span>"}
/* live: while a perp is on the chart, its latest candles every second (the server reads Hyperliquid's mid prices once a second) */
async function pvTick(){const a=EX.sym;if(!pvIs(a)||S.view!=="exec"||document.hidden||PV.liveBusy||!EX.series)return;const D=DK.data[a];if(!D)return;PV.liveBusy=true;
  try{const j=await pvGet("/api/perps/live?coin="+encodeURIComponent(pvCoin(a)));if(DK.data[a]!==D)return;
    for(const tf of ["m1","m5","m15","h1","h4","d1"]){const rows=D[tf];if(!rows)continue;for(const r of (j.tails&&j.tails[tf])||[])lvPut(rows,r,true)}
    if(j.mid)PV.mid[a]=j.mid;if(EX.sym===a)exLiveDraw()}catch(e){}finally{PV.liveBusy=false}}
setInterval(pvTick,1000);
setInterval(()=>{if(S.view==="exec"&&!document.hidden&&(pvShown().length||PV.open))pvMarkets().then(()=>{if(PV.open)pvListUi()})},30000);

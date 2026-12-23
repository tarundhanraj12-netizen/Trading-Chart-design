async function pvGet(u){const r=await fetch(u,{cache:"no-store"});const j=await r.json().catch(()=>({}));if(!r.ok){const e=new Error(j.error||("HTTP "+r.status));e.status=r.status;e.v=j.v;throw e}return j}
/* MARKET DESK M39 (T-53): the Nasdaq 100, S&P 500, Dow, gold, WTI and FX perps chart from his own cTrader files (the same market as US100,
   US500, US30, XAUUSD, USOIL and the pairs; prices differ a little, the structure is the same). Brent and the other commodities, stocks and
   crypto come from the Mac app's server (crypto from Binance there). If his files for that market are missing, the server's candles are used. */
var MK_CT={XYZ100:"US100",US100:"US100",NDX:"US100",NAS100:"US100",USTECH:"US100",NASDAQ:"US100",SP500:"US500",US500:"US500",SPX:"US500",US30:"US30",DJI:"US30",DJIA:"US30",
  GOLD:"XAUUSD",XAU:"XAUUSD",XAUUSD:"XAUUSD",CL:"USOIL",WTI:"USOIL",USOIL:"USOIL",EUR:"EURUSD",EURUSD:"EURUSD",GBP:"GBPUSD",GBPUSD:"GBPUSD",JPY:"USDJPY",USDJPY:"USDJPY",DXY:"DXY"};
function pvCt(a){if(!pvIs(a))return"";const c=pvCoin(a),i=c.indexOf(":");return i<0?"":MK_CT[c.slice(i+1).toUpperCase()]||""}
function pvOwn(a){const t=pvCt(a);return!!(t&&DK.data[a]&&DK.data[a]===DK.data[t])}
function pvWhy(e){if(e&&(e.status===404||(e.status===400&&!e.v)))return"Market Desk\u2019s server on your Mac is an older version. Run the install command again, then open Market Desk again";return e&&e.message||String(e)}
/* his files are used while they are current: a last 15m candle more than 4 days old (feed not running) means the server's candles instead */
function pvFresh(D){const L=D&&D.m15&&D.m15[D.m15.length-1];return!!L&&(Date.now()/1000-5*3600)-L[0]<4*86400}
async function pvLoad(sym){const t=pvCt(sym);
  if(t&&desk&&desk.fs){try{const D=DK.data[t]&&Date.now()-(DK.data[t].at||0)<60000?DK.data[t]:await dkLoadData(t,true);if(pvFresh(D)){DK.data[sym]=D;PV.err="";return D}}catch(e){}}
  let j;try{j=await pvGet("/api/perps/chart?coin="+encodeURIComponent(pvCoin(sym)))}catch(e){PV.err=pvWhy(e);throw e}
  const D={dec:j.dec!=null?j.dec:2,m1:j.m1||[],m5:j.m5&&j.m5.length?j.m5:null,m15:j.m15||[],h1:j.h1||[],h4:j.h4||[],d1:j.d1||[],perp:1};
  if(!D.m15.length&&!D.h1.length){PV.err="No candles for "+pvName(sym);throw new Error(PV.err)}
  PV.err="";D.at=Date.now();DK.data[sym]=D;return D}
async function pvMarkets(force){if(PV.busy||(!force&&PV.list&&Date.now()-PV.at<30000))return PV.list;PV.busy=true;
  try{const j=await pvGet("/api/perps/markets");PV.list=j.markets||[];PV.by={};for(const m of PV.list)PV.by[m.id]=m;PV.missing=j.tradeify_missing||[];PV.old=!(j.v>=2);PV.at=Date.now();PV.lerr=PV.old?pvWhy({status:404}):"";pvKeep()}
  catch(e){PV.lerr=pvWhy(e);PV.at=Date.now()}finally{PV.busy=false}return PV.list}
function pvRow(a){const m=PV.by[a],D=DK.data[a],L=D&&D.m15&&D.m15[D.m15.length-1];
  if(pvOwn(a)){const r=mdWlRow(pvCt(a),plans(weekOf(nyToday())));return Object.assign({},r,{a,bias:"",tip:pvName(a)+"  "+r.ps+(r.cs?"  "+r.cs:"")})}
  let p=PV.mid[a]||(m&&m.px)||(L?L[4]:null);const prev=m&&m.prev;
  const dec=D&&D.dec!=null?D.dec:m&&m.dec!=null?m.dec:2,c=p&&prev?(p-prev)/prev*100:null;
  const ps=p==null||!isFinite(p)?"\u2014":p.toLocaleString("en-US",{minimumFractionDigits:dec,maximumFractionDigits:dec}),cs=c==null||!isFinite(c)?"":(c<0?"\u2212":"+")+Math.abs(c).toFixed(2)+"%";
  return{a,p,c,bias:"",ps,cs,cc:c==null||!isFinite(c)?"":c<0?"dn":"up",tip:pvName(a)+"  "+ps+(cs?"  "+cs+" in 24 h":"")}}
async function pvTick(){const a=EX.sym;if(!pvIs(a)||S.view!=="exec"||document.hidden||PV.liveBusy||!EX.series||pvOwn(a))return;const D=DK.data[a];if(!D||!D.perp)return;PV.liveBusy=true;
  try{const j=await pvGet("/api/perps/live?coin="+encodeURIComponent(pvCoin(a)));if(DK.data[a]!==D)return;
    for(const tf of ["m1","m5","m15","h1","h4","d1"]){const rows=D[tf];if(!rows)continue;for(const r of (j.tails&&j.tails[tf])||[])lvPut(rows,r,true)}
    if(j.mid)PV.mid[a]=j.mid;if(EX.sym===a)exLiveDraw()}catch(e){}finally{PV.liveBusy=false}}

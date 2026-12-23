/* ---------- MARKET DESK M40 (T-54): price history for Replay ----------
   Market Desk's server on this Mac keeps the candles that come in (~/TradingCharts/history, marketdata/candle_store.py): forex.db is
   filled by the cTrader live feed (1m 30 days, 5m 180 days, 15m a year, then it only grows) and perps.db by the server for every perp
   opened on the chart (crypto from Binance: 1m 30 days, 5m 180 days, 15m a year; other perps as far back as Hyperliquid serves;
   then it only grows). A perp shown from its cTrader twin's files (M39) gets the twin's history with them. GET /api/history?sym= answers a market's candles.
   They are added to what the chart already loads, never in place of it: candles older than the first one go before it, candles newer
   than the last one after it (forex: the way the live feed's candles are added, so 1H, 4H and D follow). The loaded candles themselves
   are untouched. Read once per market and again every 5 minutes (every minute while the store has nothing yet). Off the Mac app
   (no server) nothing is added. */
var HS={};
function hsOn(){try{return/^https?:$/.test(location.protocol)&&/^(127\.0\.0\.1|localhost)$/.test(location.hostname)}catch(e){return false}}
function hsKey(sym){return pvIs(sym)?sym:(DK_CODE[sym]||sym)}
function hsGet(sym){if(!hsOn()||typeof fetch!=="function")return Promise.resolve(null);const k=hsKey(sym),h=HS[k];
  if(h&&h.p)return h.p;if(h&&Date.now()-h.at<(h.v?300000:60000))return Promise.resolve(h.v);
  const e=HS[k]={at:Date.now(),v:h?h.v:null,p:null};
  e.p=fetch("/api/history?sym="+encodeURIComponent(k),{cache:"no-store"}).then(r=>r.ok?r.json():null).catch(()=>null)
    .then(j=>{const t=j&&j.tfs;if(t&&Object.keys(t).some(x=>t[x]&&t[x].length))e.v=t;e.at=Date.now();e.p=null;return e.v});
  return e.p}
/* rows of S older than R's first, and newer than R's last */
function hsOld(R,S){if(!S||!S.length)return[];if(!R||!R.length)return S.slice();const t0=R[0][0];let i=0;while(i<S.length&&S[i][0]<t0)i++;return S.slice(0,i)}
function hsNew(R,S){if(!S||!S.length||!R||!R.length)return[];const t1=R[R.length-1][0];let i=S.length;while(i>0&&S[i-1][0]>t1)i--;return S.slice(i)}
function hsAdd(sym,D,H){if(!D||!H)return D;try{
  if(pvIs(sym)){for(const tf of ["m1","m5","m15","h1","h4","d1"]){const S=H[tf];if(!S||!S.length)continue;const R=D[tf];
      if(!R||!R.length){D[tf]=S.slice();continue}const o=hsOld(R,S);if(o.length)D[tf]=o.concat(R)}
    return D}
  const off=DK_CODE[sym]?7200:3600,n15=hsNew(D.m15,H.m15),n5=hsNew(D.m5,H.m5),n1=hsNew(D.m1,H.m1);
  const o15=hsOld(D.m15,H.m15),o5=hsOld(D.m5,H.m5),o1=hsOld(D.m1,H.m1);
  if(o15.length&&D.m15.length){const b=o15.filter(r=>!D.h1.length||r[0]<D.h1[0][0]);
    D.h1=dkResample(b,3600,0).filter(r=>!D.h1.length||r[0]<D.h1[0][0]).concat(D.h1);
    D.h4=dkResample(o15,14400,off).filter(r=>!D.h4.length||r[0]<D.h4[0][0]).concat(D.h4)}
  if(o15.length)D.m15=o15.concat(D.m15);
  if(!D.m5&&H.m5&&H.m5.length)D.m5=H.m5.slice();else if(o5.length)D.m5=o5.concat(D.m5);
  if(!D.m1||!D.m1.length)D.m1=H.m1&&H.m1.length?H.m1.slice():D.m1;else if(o1.length)D.m1=o1.concat(D.m1);
  if(n15.length||n5.length||n1.length)lvMerge(sym,D,n15,D.m5&&D.m5.length&&n5.length?n5:[],n1)}catch(e){}return D}
window.__mdHS={data:a=>DK.data[a]||null,rp:t=>{EX.rp={t,speed:1,timer:0};exApply()},step:n=>exRpStep(n),exit:()=>exRp("exit")};/* for the jsdom checks (tests/jsdom/m40_history.js) */

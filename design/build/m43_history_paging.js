/* ---------- MARKET DESK M43 (T-57): years of history, without lag ----------
   The store on his Mac (marketdata/candle_store.py) now goes back as far as each source allows on every timeframe (cTrader: 1H, 4H and D up
   to 50 years, 15m 10, 5m 5, 1m 2; Binance crypto the same; other perps what Hyperliquid serves). Holding all of it in the chart would make
   it slow, so (replacing M40's read):
   - only the Chart tab's market reads history (hsWant); other tabs load as they did before M40;
   - a chart opens with the newest 5000 kept candles of each timeframe added to what it already loads (GET /api/history?sym=);
   - when the view comes within 1500 candles of the oldest one held, the next 20000 older ones of that timeframe are read and put in front
     (GET /api/history?sym=&tf=&before=<cursor>), up to HS_MAX candles in the chart; the chart keeps its place;
   - forex 1H, 4H and D come from the store's own cTrader candles (older 15m candles still build 1H and 4H where the store has none);
   - the loaded candles themselves are untouched, so the chart opens on the same candles as before.
   While the store is still being filled back, the newest candles are read again every 2 minutes. Off the Mac app nothing is added. */
var HS={},HS_MAX=100000,HS_TFS=["m1","m5","m15","h1","h4","d1"];
function hsOn(){try{return/^https?:$/.test(location.protocol)&&/^(127\.0\.0\.1|localhost)$/.test(location.hostname)}catch(e){return false}}
function hsKey(sym){return pvIs(sym)?sym:(DK_CODE[sym]||sym)}
/* the market whose kept history a chart shows: the Chart tab's, or the cTrader twin a perp is shown from (M39) */
function hsWant(sym){const a=EX.sym;return!!a&&(sym===a||(pvIs(a)&&typeof pvCt==="function"&&pvCt(a)===sym))}
async function hsFetch(q){const r=await fetch("/api/history?"+q,{cache:"no-store"});return r.ok?r.json():null}
function hsGet(sym){if(!hsOn()||typeof fetch!=="function")return Promise.resolve(null);const k=hsKey(sym),h=HS[k];
  if(h&&h.p)return h.p;if(h&&(h.v&&!h.fill||Date.now()-h.at<(h.v?120000:60000)))return Promise.resolve(h.v);
  const e=HS[k]=h||{v:null,cur:{},more:{},fill:false};e.at=Date.now();
  e.p=hsFetch("sym="+encodeURIComponent(k)).catch(()=>null).then(j=>{e.p=null;e.at=Date.now();if(!j||!j.tfs)return e.v;
    const v=e.v||{},F=j.first||{},M=j.more||{};for(const tf of HS_TFS){const N=j.tfs[tf];if(!Array.isArray(N)||!N.length)continue;const O=v[tf]||[],o=hsOld(N,O);
      v[tf]=o.concat(N);if(!o.length){e.cur[tf]=F[tf];e.more[tf]=M[tf]!=null}}
    e.fill=!!j.filling;e.v=Object.keys(v).length?v:null;return e.v}).catch(()=>{e.p=null;return e.v});
  return e.p}
/* rows of S older than R's first, and newer than R's last */
function hsOld(R,S){if(!S||!S.length)return[];if(!R||!R.length)return S.slice();const t0=R[0][0];let i=0;while(i<S.length&&S[i][0]<t0)i++;return S.slice(0,i)}
function hsNew(R,S){if(!S||!S.length||!R||!R.length)return[];const t1=R[R.length-1][0];let i=S.length;while(i>0&&S[i-1][0]>t1)i--;return S.slice(i)}
function hsAdd(sym,D,H){if(!D)return D;D.hs=1;if(!H)return D;try{
  if(pvIs(sym)){for(const tf of HS_TFS){const S=H[tf];if(!S||!S.length)continue;const R=D[tf];
      if(!R||!R.length){D[tf]=S.slice();continue}const o=hsOld(R,S);if(o.length)D[tf]=o.concat(R)}
    return D}
  const off=DK_CODE[sym]?7200:3600,n15=hsNew(D.m15,H.m15),n5=hsNew(D.m5,H.m5),n1=hsNew(D.m1,H.m1);
  const o15=hsOld(D.m15,H.m15),o5=hsOld(D.m5,H.m5),o1=hsOld(D.m1,H.m1);
  for(const tf of ["h1","h4","d1"]){const o=hsOld(D[tf],H[tf]);if(o.length)D[tf]=o.concat(D[tf]||[])}
  if(o15.length&&D.m15.length){if(!(H.h1&&H.h1.length))D.h1=dkResample(o15,3600,0).filter(r=>!D.h1.length||r[0]<D.h1[0][0]).concat(D.h1);
    if(!(H.h4&&H.h4.length))D.h4=dkResample(o15,14400,off).filter(r=>!D.h4.length||r[0]<D.h4[0][0]).concat(D.h4)}
  if(o15.length)D.m15=o15.concat(D.m15);
  if(!D.m5&&H.m5&&H.m5.length)D.m5=H.m5.slice();else if(o5.length)D.m5=o5.concat(D.m5);
  if(!D.m1||!D.m1.length)D.m1=H.m1&&H.m1.length?H.m1.slice():D.m1;else if(o1.length)D.m1=o1.concat(D.m1);
  if(n15.length||n5.length||n1.length)lvMerge(sym,D,n15,D.m5&&D.m5.length&&n5.length?n5:[],n1)}catch(e){}return D}
/* older candles as the view nears the oldest one held */
async function hsMore(){if(!hsOn()||S.view!=="exec"||!EX.chart||!EX.series||document.hidden)return;const a=EX.sym,D=DK.data[a];if(!D||!D.hs)return;
  const tf=EX.tf==="w1"||EX.tf==="mo1"?"d1":EX.tf,sym=pvIs(a)&&!D.perp?pvCt(a):a,k=hsKey(sym),h=HS[k];if(!h||!h.v||h.busy||!(D[tf]&&D[tf].length))return;
  if(D[tf].length>=HS_MAX||!(h.more[tf]||(h.fill&&h.cur[tf]!=null))||(h.wait&&Date.now()<h.wait))return;
  let r=null;try{r=EX.chart.timeScale().getVisibleLogicalRange()}catch(e){}if(!r||r.from>1500)return;
  h.busy=true;try{const j=await hsFetch("sym="+encodeURIComponent(k)+"&tf="+tf+"&before="+h.cur[tf]);if(!j||!j.rows){h.wait=Date.now()+30000;return}
    if(!j.rows.length){h.more[tf]=false;if(h.fill)h.wait=Date.now()+120000;return}
    const H=h.v,o=hsOld(H[tf]||[],j.rows);H[tf]=o.concat(H[tf]||[]);h.cur[tf]=j.first;h.more[tf]=j.more!=null;
    const E=DK.data[a];if(E&&E[tf]){const p=hsOld(E[tf],j.rows);if(p.length){E[tf]=p.concat(E[tf]);if(EX.sym===a)exSetData()}}}catch(e){h.wait=Date.now()+30000}finally{h.busy=false}}
setInterval(hsMore,250);
window.__mdHS={data:a=>DK.data[a]||null,hs:()=>HS,rp:t=>{EX.rp={t,speed:1,timer:0};exApply()},step:n=>exRpStep(n),exit:()=>exRp("exit")};/* for the checks (tests/jsdom/m43_history_paging.js) */

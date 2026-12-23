/* ---------- MARKET DESK M38 (T-52): the Markets card in groups by market type (Chart tab, left column) ----------
   Tarun (23 Dec): "complete market watchlist redesign, since it is not easy to navigate now", "same layout we design earlier",
   "Remove company names", "segregate get them in the market watchlist as per their type". The rows are the Dec 16 board's
   (round symbol, symbol, weekly bias, price, change) in groups: This week (his starred markets), Indices, Commodities, Crypto,
   Stocks, Forex, More. Each group folds on its header (kept in this browser as sfpWlFold). One search box finds his markets by symbol
   or name and, under them, every other market to add (the All perps list, stars as before). "+" opens that list.
   A perp that is the same market as one of his (mkTw: Nasdaq 100 -> US100, gold -> XAUUSD ...) is shown once, as his market.
   Prices, changes, bias, the live refresh (mdWlLive: rows keep data-mk, .mkp and .mkq), picking a market (data-exsym), the perps list
   (sfpPerps, pvPin, pvPickList) and the folded strip are unchanged. No company names. */
var WL={fold:(()=>{try{const v=JSON.parse(localStorage.getItem("sfpWlFold")||"[]");return Array.isArray(v)?v.filter(x=>typeof x==="string"):[]}catch(e){return[]}})()};
const WL_G=[["week","This week"],["idx","Indices"],["cmd","Commodities"],["cry","Crypto"],["stk","Stocks"],["fx","Forex"],["more","More"]];
const WL_FX={EUR:"Euro",USD:"US Dollar",GBP:"British Pound",JPY:"Japanese Yen",AUD:"Australian Dollar",NZD:"New Zealand Dollar",CHF:"Swiss Franc",CAD:"Canadian Dollar"};
const WL_NM={XAUUSD:"Gold",XAGUSD:"Silver",USOIL:"WTI crude oil",UKOIL:"Brent crude oil",US100:"Nasdaq 100",US500:"S&P 500",US30:"Dow Jones 30",DXY:"US Dollar Index",GER40:"DAX 40",UK100:"FTSE 100",JP225:"Nikkei 225"};
/* the full name of one of his markets, for the search and the tooltip */
function wlName(a){if(pvIs(a))return pvName(a);if(WL_NM[a])return WL_NM[a];if(/^[A-Z]{6}$/.test(a)&&WL_FX[a.slice(0,3)]&&WL_FX[a.slice(3)])return WL_FX[a.slice(0,3)]+" / "+WL_FX[a.slice(3)];return a}
/* the group a market belongs in */
function wlGroup(a){if(pvIs(a)&&mkTw(a)===a){const m=PV.by[a];if(m&&(m.group||m.tgroup)){const t=pvType(m);return t==="Indices"?"idx":t==="Commodities"?"cmd":t==="Crypto"?"cry":t==="Stocks"?"stk":t==="FX"?"fx":"more"}}
  const c=wkCls(mkTw(a));return c==="Index"||c==="Dollar index"?"idx":c==="Commodity"?"cmd":c==="Crypto"?"cry":c==="Stock"?"stk":c==="Forex"?"fx":"more"}
/* his markets, then his perps that aren't the same market as one of them (unless that perp is the one on the chart) */
function wlMarkets(){const A=assets(),L=A.slice();for(const a of pvShown()){const t=mkTw(a);if(L.indexOf(a)<0&&(a===EX.sym||!(t!==a&&A.indexOf(t)>=0)))L.push(a)}return L}
function wlRow(r,P){const a=r.a,on=a===EX.sym,pv=pvIs(a),tip=r.tip;
  return'<button type="button" class="mkr'+(on?" on":"")+'" data-exsym="'+esc(a)+'" data-mk="'+esc(a)+'" title="'+esc(tip)+'" aria-label="'+esc(tip)+'"'+(on?' aria-current="true"':"")+'>'+mkIcon(a,18,on?"var(--sel)":"var(--card)")+
    '<span class="mkn">'+esc(pv?pvLabel(a):a)+mdBias(r)+'</span><span class="mkp'+(r.p==null?" na":"")+'">'+esc(r.ps)+'</span><span class="mkq '+r.cc+'">'+esc(r.cs)+'</span></button>'}
function wlMatch(a,q){if(!q)return true;const f=((pvIs(a)?pvLabel(a)+" "+pvCoin(a):a)+" "+wlName(a)+" "+mkTw(a)).toLowerCase();return q.split(/\s+/).every(w=>f.indexOf(w)>=0)}
function wlBody(){const P=plans(weekOf(nyToday())),q=String(PV.q||"").trim().toLowerCase(),G={};for(const k of WL_G)G[k[0]]=[];
  for(const a of wlMarkets()){if(!wlMatch(a,q))continue;const r=mdWlRow(a,P);G[wlGroup(a)].push(r);if(!q&&!pvIs(a)&&P[a]&&P[a].star)G.week.push(r)}
  let h=WL_G.map(([k,t])=>{const L=G[k];if(!L.length)return"";const off=!q&&WL.fold.indexOf(k)>=0;
    return'<div class="wlgr" data-wlk="'+k+'"><button type="button" class="wlg" data-wlg="'+k+'" aria-expanded="'+!off+'"'+(q?" disabled":"")+'><svg viewBox="0 0 10 10" aria-hidden="true"><path d="M2.5 3.8L5 6.3l2.5-2.5"/></svg><span>'+esc(t)+'</span><em>'+L.length+'</em>'+(k==="week"?'<small>\u2605 starred</small>':"")+'</button>'+
      (off?"":'<div class="mkl'+(L.some(r=>pvIs(r.a))?" pvl":"")+'">'+L.map(r=>wlRow(r,P)).join("")+'</div>')+'</div>'}).join("");
  const more=t=>'<div class="pvpk wlmore" role="group" aria-label="'+t+'"><div class="wlsh">'+t+'</div><div class="pvls" role="list">'+pvPickList()+'</div></div>';
  if(q)return wlBodyMine(G,P)+more("All perps");
  return(PV.open?more("Add markets"):"")+h}
function wlBodyMine(G,P){let h="";for(const [k,t] of WL_G){if(k==="week"||!G[k].length)continue;h+='<div class="wlsh">'+esc(t)+'</div><div class="mkl'+(G[k].some(r=>pvIs(r.a))?" pvl":"")+'">'+G[k].map(r=>wlRow(r,P)).join("")+'</div>'}
  return h||'<p class="wlnote">None of your markets match</p>'}
function wlCard(){if(!PV.at&&!PV.busy)setTimeout(()=>pvMarkets().then(()=>{pvKeep();mdWlLive();if(PV.open||PV.q)wlRefresh()}),0);
  return'<section class="mkc wlc" aria-label="Markets"><div class="mkh"><span>MARKETS</span><button type="button" class="wlplus" data-pvpick="1" aria-expanded="'+PV.open+'" title="'+(PV.open?"Close the list of markets to add":"Add markets")+'" aria-label="'+(PV.open?"Close the list of markets to add":"Add markets")+'"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="'+(PV.open?"M4.5 4.5l7 7M11.5 4.5l-7 7":"M8 3.5v9M3.5 8h9")+'"/></svg></button></div>'+
    '<div class="wls"><svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="7" cy="7" r="4.6"/><path d="M10.5 10.5l3 3"/></svg><input type="search" class="pvq wlq" data-pvq="1" placeholder="Find a market" aria-label="Find a market" value="'+esc(PV.q||"")+'" autocomplete="off" spellcheck="false"></div>'+
    '<div class="wlb">'+wlBody()+'</div><div class="mkd"></div></section>'}
function wlRefresh(){const b=document.querySelector("#side .wlb");if(!b)return;const y=b.scrollTop;b.innerHTML=wlBody();b.scrollTop=y;mdWlLive()}
function wlFold(k){const i=WL.fold.indexOf(k);if(i>=0)WL.fold.splice(i,1);else WL.fold.push(k);try{localStorage.setItem("sfpWlFold",JSON.stringify(WL.fold))}catch(e){}wlRefresh()}
/* the group headers fold; typing in the box re-draws the groups (the All perps code keeps PV.q and the .pvls list as before) */
document.addEventListener("click",e=>{const t=e.target&&e.target.closest&&e.target.closest("#side [data-wlg],#side .wlc [data-pvx]");if(!t)return;
  if(t.hasAttribute("data-pvx")){PV.q="";return}e.stopImmediatePropagation();e.preventDefault();wlFold(t.getAttribute("data-wlg"))},true);
document.addEventListener("click",e=>{if(e.target&&e.target.closest&&e.target.closest("#side .wlc [data-pvpin]"))setTimeout(wlRefresh,0)},true);
document.addEventListener("input",e=>{const t=e.target;if(t&&t.matches&&t.matches("#side .wlc [data-pvq]")){PV.q=t.value;if(PV.q&&!PV.list)pvMarkets().then(()=>{if(PV.q)wlRefresh()});wlRefresh()}});
document.addEventListener("keydown",e=>{const t=e.target;if(e.key==="Escape"&&t&&t.matches&&t.matches("#side .wlc [data-pvq]")&&PV.q&&!PV.open){PV.q="";t.value="";wlRefresh()}});
/* END MARKET DESK M38 */

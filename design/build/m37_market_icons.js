/* ---------- MARKET DESK M37 (T-51): one icon for every market, and perps in every tab ----------
   ICONS. mkIcon(a,px,ring) is the one function that draws any market's icon (HTML, sized px):
   - cTrader markets: their existing flags and index badges (mdSym), unchanged;
   - a perp that is the same market as one of them (Nasdaq 100 = US100, S&P 500 = US500, gold = XAUUSD, WTI and Brent = USOIL, EUR = EURUSD …):
     that market's icon, so NQ looks the same on every tab;
   - every other perp: mkIconSvg(a,px), drawn here with no file or network: a coin (crypto, in its usual colour where known), a tile with the
     ticker (stocks), the element symbol (silver Ag, copper Cu, platinum Pt, palladium Pd), a flame (natural gas), a code badge (other indices).
   Other panels can call mkIcon / mkIconSvg; nothing here reads or writes storage. */
var MKI_COIN={BTC:["#F7931A","#fff","\u20bf"],ETH:["#627EEA","#fff","\u039e"],SOL:["#14F195","#0b0f14","S"],XRP:["#23292F","#fff","X"],BNB:["#F3BA2F","#1a1a1a","B"],
  HYPE:["#50D2C1","#062a26","H"],ZEC:["#F4B728","#1a1a1a","Z"],DOGE:["#C2A633","#1a1a1a","D"],PAXG:["#E4CE4E","#1a1a1a","Au"]};
var MKI_MTL={SILVER:["#C9CED6","#20262e","Ag"],COPPER:["#B87333","#fff","Cu"],PLATINUM:["#E3E4E6","#20262e","Pt"],PALLADIUM:["#CED0DD","#20262e","Pd"]};
/* a perp that is the same market as a cTrader one: its news, session class and icon follow that market */
var MK_TW={XYZ100:"US100",US100:"US100",NDX:"US100",NAS100:"US100",USTECH:"US100",NASDAQ:"US100",SP500:"US500",US500:"US500",SPX:"US500",US30:"US30",DJI:"US30",DJIA:"US30",
  GOLD:"XAUUSD",XAU:"XAUUSD",XAUUSD:"XAUUSD",CL:"USOIL",WTI:"USOIL",USOIL:"USOIL",OIL:"USOIL",BRENTOIL:"USOIL",BRENT:"USOIL",UKOIL:"USOIL",
  EUR:"EURUSD",EURUSD:"EURUSD",GBP:"GBPUSD",GBPUSD:"GBPUSD",JPY:"USDJPY",USDJPY:"USDJPY",DXY:"DXY"};
function mkTw(a){if(!pvIs(a))return a;const c=pvCoin(a),i=c.indexOf(":");if(i<0)return a;return MK_TW[c.slice(i+1).toUpperCase()]||a}
function mkName(a){return pvIs(a)?pvLabel(a):a}
function mkHue(s){let h=0;for(const ch of String(s))h=(h*31+ch.charCodeAt(0))>>>0;return h%360}
function mkIconSvg(a,px){px=px||18;const c=pvIs(a)?pvCoin(a):String(a),i=c.indexOf(":"),dex=i>=0,t=c.slice(i+1),T=t.replace(/^k(?=[A-Z])/,"").toUpperCase(),m=PV.by[a]||{},g=m.group||(dex?"Stocks and more":"Crypto");
  const o='<svg class="wt-bdg mki" width="'+px+'" height="'+px+'" viewBox="0 0 18 18" aria-hidden="true">',tx=(s,f,z)=>'<text x="9" y="'+(z>7?12.4:11.8)+'" text-anchor="middle" font-family="Inter,system-ui,sans-serif" font-weight="700" font-size="'+z+'" fill="'+f+'">'+esc(s)+'</text>';
  let k=!dex&&MKI_COIN[T];if(k)return o+'<circle cx="9" cy="9" r="9" fill="'+k[0]+'"/>'+tx(k[2],k[1],k[2].length>1?7.5:9.5)+'</svg>';
  k=MKI_MTL[T];if(k)return o+'<circle cx="9" cy="9" r="9" fill="'+k[0]+'"/>'+tx(k[2],k[1],8)+'</svg>';
  if(/^(NATGAS|NG|GAS|NATURALGAS)$/.test(T))return o+'<circle cx="9" cy="9" r="9" fill="#1E5FD8"/><path d="M9 3.6c.5 2.2 3.4 3.4 3.4 6.5A3.4 3.4 0 0 1 9 13.5a3.4 3.4 0 0 1-3.4-3.4c0-1.7 1-2.6 1.6-3.4.2 1 .7 1.6 1.3 1.9C8.2 6.9 8.4 5 9 3.6z" fill="#FFB547"/></svg>';
  if(/^(HO|HEATINGOIL)$/.test(T))return o+'<circle cx="9" cy="9" r="9" fill="#2A2F36"/><path d="M9 3.5c2 2.6 3.6 4.6 3.6 6.6A3.6 3.6 0 0 1 9 13.7a3.6 3.6 0 0 1-3.6-3.6C5.4 8.1 7 6.1 9 3.5z" fill="#E8EEF5"/></svg>';
  const sh=m.short&&m.short!==t?m.short:T;
  if(g==="Indices")return o+'<circle cx="9" cy="9" r="9" fill="#1F3A68"/>'+tx(sh.slice(0,sh.length>3?2:3),"#fff",sh.length>2?6:7.5)+'</svg>';
  if(g==="Commodities")return o+'<circle cx="9" cy="9" r="9" fill="#5B4A2E"/>'+tx(sh.slice(0,2),"#fff",7.5)+'</svg>';
  const h=mkHue(T);
  if(dex)return o+'<rect x="0.5" y="0.5" width="17" height="17" rx="4.5" fill="hsl('+h+',42%,38%)"/>'+tx(T.slice(0,T.length>4?2:Math.min(3,T.length)),"#fff",T.length>2?6:7.5)+'</svg>';
  return o+'<circle cx="9" cy="9" r="9" fill="hsl('+h+',50%,40%)"/>'+tx(T.slice(0,2),"#fff",7.5)+'</svg>'}
function mkIcon(a,px,ring){if(!pvIs(a))return mdSym(a,px,ring||"var(--card)");const t=mkTw(a);return t!==a?mdSym(t,px,ring||"var(--card)"):mkIconSvg(a,px)}
/* PERPS IN EVERY TAB. The perps in your list (the star in All perps) join your markets on every tab: assetsAll() = your markets, then
   those perps. Each tab loads their candles the same way as on the Chart tab (dkLoadData -> the server). A perp that is the same market as
   a cTrader one gets that market's news, auctions, earnings and session class (pvAlias); any other perp gets US dollar news. */
function pvAlias(a){const t=mkTw(a);if(t===a||pvAlias[a])return;pvAlias[a]=1;
  if(CUR[t])CUR[a]=CUR[t];if(EC_OWN[t])EC_OWN[a]=EC_OWN[t];if(EC_AUCT[t])EC_AUCT[a]=EC_AUCT[t];if(EC_IDX[t])EC_IDX[a]=EC_IDX[t]}
/* only perps he added himself (the star in All perps), not the Chart tab's starting three */
function pvSaved(){try{const v=JSON.parse(localStorage.getItem("sfpPerps")||"null");return Array.isArray(v)?v.filter(pvIs).slice(0,30):[]}catch(e){return[]}}
function assetsAll(){const A=assets(),P=pvSaved().filter(x=>A.indexOf(x)<0);for(const x of P)pvAlias(x);return A.concat(P)}
function pvCls(a){const t=mkTw(a);if(t!==a)return wkCls(t);const g=(PV.by[a]||{}).group;return g==="Indices"?"Index":g==="Commodities"?"Commodity":g==="Crypto"||!g&&pvCoin(a).indexOf(":")<0?"Crypto":"Stock"}
/* names and groups of the perps you keep, remembered in this browser, so every tab can name them before the list loads */
(function(){try{const j=JSON.parse(localStorage.getItem("sfpPerpsInfo")||"{}");for(const id in j)if(pvIs(id)&&!PV.by[id]){const v=j[id];PV.by[id]={id,coin:pvCoin(id),name:v[0],short:v[1],group:v[2],dex:v[3],ticker:v[4]}}}catch(e){}})();
function pvKeep(){try{const o={};for(const m of PV.list||[])if(m.dex||m.tradeify!=null||pvPins().indexOf(m.id)>=0)o[m.id]=[m.name,m.short,m.group,m.dex,m.ticker];localStorage.setItem("sfpPerpsInfo",JSON.stringify(o))}catch(e){}}
setTimeout(()=>{if(!pvSaved().length||typeof fetch!=="function")return;pvMarkets().then(()=>{pvKeep();if(S.view!=="exec"&&S.view!=="study"&&!document.querySelector("#main input:focus,#main textarea:focus,#main select:focus"))render()})},2500);

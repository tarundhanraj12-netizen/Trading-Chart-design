function pvName(a){const c=pvCoin(a),i=c.indexOf(":"),m=PV.by[a];if(i<0)return c+"-PERP";return(m?m.name:c.slice(i+1))+" perp"}
function pvLabel(a){const c=pvCoin(a),i=c.indexOf(":"),m=PV.by[a];return i<0?c+"-PERP":m?m.name:c.slice(i+1)}
function pvRow(a){const m=PV.by[a],D=DK.data[a],L=D&&D.m15&&D.m15[D.m15.length-1];let p=PV.mid[a]||(m&&m.px)||(L?L[4]:null);const prev=m&&m.prev;
  const dec=D&&D.dec!=null?D.dec:m&&m.dec!=null?m.dec:2,c=p&&prev?(p-prev)/prev*100:null;
  const ps=p==null||!isFinite(p)?"\u2014":p.toLocaleString("en-US",{minimumFractionDigits:dec,maximumFractionDigits:dec}),cs=c==null||!isFinite(c)?"":(c<0?"\u2212":"+")+Math.abs(c).toFixed(2)+"%";
  return{a,p,c,bias:"",ps,cs,cc:c==null||!isFinite(c)?"":c<0?"dn":"up",tip:pvName(a)+"  "+ps+(cs?"  "+cs+" in 24 h":"")}}
/* All perps: by market type (Indices, Commodities, Crypto, Stocks, FX, More); in each, the markets of his prop firm first (its own order),
   then the rest, busiest first. No company names are shown (Tarun, 23 Dec: "Remove company names like hyperliquid and tradiefy"). */
var PV_TYPES=[["Indices","Indices"],["Commodities","Commodities"],["Crypto","Crypto"],["Stocks","Stocks"],["FX","FX"],["More","More"]];
function pvType(m){const g=m.tgroup||m.group||"Crypto";return g==="Stocks and more"?(m.tradeify!=null?"Stocks":"More"):g}
function pvPickList(){if(!PV.list)return'<p class="pvnote">'+(PV.lerr?"Couldn\u2019t load the perps list: "+esc(PV.lerr):"Loading perps\u2026")+'</p>';
  const q=PV.q.trim().toLowerCase(),pins=pvPins(),L=PV.list.filter(m=>pvMatch(m,q));
  if(!L.length)return'<p class="pvnote">No perp matches \u201c'+esc(PV.q)+'\u201d</p>';
  const seen={},row=m=>{const r=pvRow(m.id),pin=pins.indexOf(m.id)>=0;let nm=m.dex?m.name:m.coin;seen[nm]=(seen[nm]||0)+1;if(seen[nm]>1)nm+=" ("+seen[nm]+")";
    return'<div class="pvi" role="listitem"><button type="button" class="mkr'+(m.id===EX.sym?" on":"")+'" data-exsym="'+esc(m.id)+'" data-pvx="1" title="Open '+esc(r.tip)+'">'+pvIcon(m.id,16)+
      '<span class="mkn">'+esc(nm)+'</span><span class="mkp'+(r.p==null?" na":"")+'">'+esc(r.ps)+'</span><span class="mkq '+r.cc+'">'+esc(r.cs)+'</span></button>'+
      '<button type="button" class="pvs" data-pvpin="'+esc(m.id)+'" aria-pressed="'+pin+'" title="'+(pin?"Remove from":"Add to")+' your markets on every tab" aria-label="'+(pin?"Remove ":"Add ")+esc(pvName(m.id))+(pin?" from":" to")+' your markets">'+(pin?"\u2605":"\u2606")+'</button></div>'};
  let h=!q&&(PV.missing||[]).length?'<p class="pvnote">Not available right now: '+esc(PV.missing.join(", "))+'</p>':"";
  for(const [g,t] of PV_TYPES){const G=L.filter(m=>pvType(m)===g).sort((x,y)=>(x.tradeify==null)-(y.tradeify==null)||(x.tradeify!=null?x.tradeify-y.tradeify:(y.vol||0)-(x.vol||0)));
    if(G.length)h+='<p class="pvgh">'+esc(t)+' \u00b7 '+G.length+'</p>'+G.map(row).join("")}
  return h}
function pvSec(){const n=PV.list?PV.list.length:0;if(!PV.at&&!PV.busy)setTimeout(()=>pvMarkets().then(()=>{pvKeep();mdWlLive();if(PV.open)pvListUi()}),0);
  return'<div class="mkh pvh"><span>PERPS</span><button type="button" class="pvall" data-pvpick="1" aria-expanded="'+PV.open+'">'+(PV.open?"Done":"All perps")+'</button></div>'+
    (PV.open?'<div class="pvpk" role="group" aria-label="All perps"><input type="search" class="pvq" data-pvq="1" placeholder="'+(n?"Find one of "+n+" perps":"Find a perp")+'" aria-label="Find a perp" value="'+esc(PV.q)+'" autocomplete="off" spellcheck="false"><div class="pvls" role="list">'+pvPickList()+'</div></div>':"")+
    '<div class="mkl pvl">'+pvRowsHtml()+'</div>'}
function pvNoData(a){return"<b>No prices for "+esc(pvName(a))+"</b><span>"+(PV.err?esc(PV.err)+". ":"")+"Perps are read through Market Desk on your Mac (its server). Check the internet connection; if it keeps saying this, run the install command again. The chart tries again in a minute.</span>"}

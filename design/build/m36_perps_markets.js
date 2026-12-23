function pvName(a){const c=pvCoin(a),i=c.indexOf(":"),m=PV.by[a];if(i<0)return c+"-PERP";return(m?m.name:c.slice(i+1))+" perp \u00b7 "+c.slice(0,i)}
/* MARKET DESK M36 (T-50): the short name in a row (a builder market's perp by its plain name, "Nasdaq 100"), and the search */
function pvLabel(a){const c=pvCoin(a),i=c.indexOf(":"),m=PV.by[a];return i<0?c+"-PERP":m?m.name:c.slice(i+1)}
function pvMatch(m,q){if(!q)return true;const f=(m.find||"")+" "+m.coin.toLowerCase()+" "+String(m.name||"").toLowerCase();return q.split(/\s+/).every(w=>f.indexOf(w)>=0)}
async function pvMarkets(force){if(PV.busy||(!force&&PV.list&&Date.now()-PV.at<30000))return PV.list;PV.busy=true;
  try{const j=await pvGet("/api/perps/markets");PV.list=j.markets||[];PV.by={};for(const m of PV.list)PV.by[m.id]=m;PV.missing=j.tradeify_missing||[];PV.at=Date.now();PV.lerr=""}
  catch(e){PV.lerr=e.message||String(e);PV.at=Date.now()}finally{PV.busy=false}return PV.list}
function pvRow(a){const m=PV.by[a],D=DK.data[a],L=D&&D.m15&&D.m15[D.m15.length-1];let p=PV.mid[a]||(m&&m.px)||(L?L[4]:null);const prev=m&&m.prev;
  const dec=D&&D.dec!=null?D.dec:m&&m.dec!=null?m.dec:2,c=p&&prev?(p-prev)/prev*100:null;
  const ps=p==null||!isFinite(p)?"\u2014":p.toLocaleString("en-US",{minimumFractionDigits:dec,maximumFractionDigits:dec}),cs=c==null||!isFinite(c)?"":(c<0?"\u2212":"+")+Math.abs(c).toFixed(2)+"%";
  const where=m&&m.dex?" \u00b7 "+m.coin+" on "+(m.venue&&m.venue!==m.dex?m.venue+" ("+m.dex+")":m.dex)+", Hyperliquid":" \u00b7 Hyperliquid";
  return{a,p,c,bias:"",ps,cs,cc:c==null||!isFinite(c)?"":c<0?"dn":"up",tip:pvName(a)+"  "+ps+(cs?"  "+cs+" in 24 h":"")+where+(m&&m.tradeify!=null?" \u00b7 on Tradeify Perps":"")}}
function pvIcon(a,px){const m=PV.by[a],c=pvCoin(a),t=(m&&m.short)||c.slice(c.indexOf(":")+1).replace(/^k(?=[A-Z])/,"");return'<span class="mkbg pvbg" aria-hidden="true" style="width:'+px+'px;height:'+px+'px;font-size:'+Math.max(7,Math.round(px*.44))+'px">'+esc(t.slice(0,2))+'</span>'}
function pvRowsHtml(){return pvShown().map(a=>{const r=pvRow(a),on=a===EX.sym;
  return'<button type="button" class="mkr'+(on?" on":"")+'" data-exsym="'+esc(a)+'" data-mk="'+esc(a)+'" title="'+esc(r.tip)+'" aria-label="'+esc(r.tip)+'"'+(on?' aria-current="true"':"")+'>'+pvIcon(a,16)+
    '<span class="mkn">'+esc(pvLabel(a))+'</span><span class="mkp'+(r.p==null?" na":"")+'">'+esc(r.ps)+'</span><span class="mkq '+r.cc+'">'+esc(r.cs)+'</span></button>'}).join("")}
/* All perps: Tradeify Perps' markets first (in Tradeify's order), then every other Hyperliquid perp by group (Indices, Commodities, FX,
   Stocks and more, Crypto), busiest first; the search matches names, tickers, futures roots (NQ, ES, CL, GC) and the app's symbols */
function pvPickList(){if(!PV.list)return'<p class="pvnote">'+(PV.lerr?"Couldn\u2019t load the perps list: "+esc(PV.lerr):"Loading Hyperliquid\u2019s perps\u2026")+'</p>';
  const q=PV.q.trim().toLowerCase(),pins=pvPins(),L=PV.list.filter(m=>pvMatch(m,q));
  if(!L.length)return'<p class="pvnote">No perp matches \u201c'+esc(PV.q)+'\u201d</p>';
  const row=m=>{const r=pvRow(m.id),pin=pins.indexOf(m.id)>=0,nm=m.dex?m.name:m.coin;
    return'<div class="pvi" role="listitem"><button type="button" class="mkr'+(m.id===EX.sym?" on":"")+'" data-exsym="'+esc(m.id)+'" data-pvx="1" title="Open '+esc(r.tip)+'">'+pvIcon(m.id,16)+
      '<span class="mkn">'+esc(nm)+'</span><span class="mkp'+(r.p==null?" na":"")+'">'+esc(r.ps)+'</span><span class="mkq '+r.cc+'">'+esc(r.cs)+'</span></button>'+
      '<button type="button" class="pvs" data-pvpin="'+esc(m.id)+'" aria-pressed="'+pin+'" title="'+(pin?"Remove from":"Keep in")+' your perps list" aria-label="'+(pin?"Remove ":"Keep ")+esc(pvName(m.id))+(pin?" from":" in")+' your perps list">'+(pin?"\u2605":"\u2606")+'</button></div>'};
  const head=(t,n)=>'<p class="pvgh">'+esc(t)+' \u00b7 '+n+'</p>',T=L.filter(m=>m.tradeify!=null).sort((x,y)=>x.tradeify-y.tradeify);let h="";
  if(T.length||(!q&&(PV.missing||[]).length))h+=head("Tradeify Perps",T.length)+T.map(row).join("")+(!q&&(PV.missing||[]).length?'<p class="pvnote">Not on Hyperliquid right now: '+esc(PV.missing.join(", "))+'</p>':"");
  for(const g of ["Indices","Commodities","FX","Stocks and more","Crypto"]){const G=L.filter(m=>m.tradeify==null&&(m.group||"Crypto")===g);if(G.length)h+=head(T.length?(g==="Crypto"?"Other crypto":"Other "+g.charAt(0).toLowerCase()+g.slice(1)):g,G.length)+G.map(row).join("")}
  return h}
function pvStrip(){const L=pvShown();if(!L.length)return"";
  return'<div class="lsmk pvst" role="group" aria-label="Perps">'+L.map(a=>{const r=pvRow(a),on=a===EX.sym,m=PV.by[a],c=pvCoin(a);
    return'<button type="button" class="lsm'+(on?" on":"")+'" data-exsym="'+esc(a)+'" data-mk="'+esc(a)+'" title="'+esc(r.tip)+'" aria-label="'+esc(r.tip)+'"'+(on?' aria-current="true"':"")+'>'+pvIcon(a,16)+'<span class="lsc">'+esc(((m&&m.dex&&m.short)||c.slice(c.indexOf(":")+1)).slice(0,5))+'</span></button>'}).join("")+'</div>'}

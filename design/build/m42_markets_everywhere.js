/* MARKET DESK M42 (T-56): every market can be added from every tab. Tarun (23 Dec): "why dont we have all these markets on other tabs too ?"
   One "Add markets" panel, opened by the + on the Week and Calendar Markets columns and by "+ Add markets" on the Journal: a search box
   and every market, his own and every perp, in the Markets card's groups (Indices, Commodities, Crypto, Stocks, Forex, More), with icons
   and no company names. Adding a perp puts it in his list (sfpPerps, the same list as the stars in All perps), so it shows on every tab.
   It reuses the Markets card's grouping and search (WL_G, wlGroup, wlMatch, wlName) and the perps list (PV.list, pvType, pvMatch).
   The Journal's market tiles and the Insights market filter are grouped by the same types when more than one type is there. */
var MP={el:null,q:"",at:null};
function mpKey(m){const t=pvType(m);return t==="Indices"?"idx":t==="Commodities"?"cmd":t==="Crypto"?"cry":t==="Stocks"?"stk":t==="FX"?"fx":"more"}
function mpBtn(cls){return'<button type="button" class="mpopen'+(cls?" "+cls:"")+'" data-mpopen="1" aria-haspopup="dialog" aria-expanded="'+!!MP.el+'" title="Add markets" aria-label="Add markets"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 3.5v9M3.5 8h9"/></svg></button>'}
/* a list in the Markets card's type groups: one header per type when more than one type is there */
function mkGroups(L){const G={};for(const [k] of WL_G)G[k]=[];for(const a of L)G[wlGroup(a)].push(a);return WL_G.filter(([k])=>k!=="week"&&G[k].length).map(([k,t])=>[k,t,G[k]])}
function mkGrouped(L,f){const U=mkGroups(L);if(U.length<2)return L.map(f).join("");return U.map(([k,t,A])=>'<p class="mpgh">'+esc(t)+' \u00b7 '+A.length+'</p>'+A.map(f).join("")).join("")}
function mkOpts(L,sel){const o=a=>'<option value="'+esc(a)+'"'+(sel===a?" selected":"")+'>'+esc(mkName(a))+'</option>',U=mkGroups(L);
  return U.length<2?L.map(o).join(""):U.map(([k,t,A])=>'<optgroup label="'+esc(t)+'">'+A.map(o).join("")+'</optgroup>').join("")}
function mpBody(){const q=MP.q.trim().toLowerCase(),A=assets(),pins=pvPins(),full=pins.length>=30,G={};for(const [k] of WL_G)G[k]=[];
  for(const a of A)if(wlMatch(a,q))G[wlGroup(a)].push({a,mine:1});
  const P=PV.list?PV.list.filter(m=>A.indexOf(m.id)<0&&pvMatch(m,q)).sort((x,y)=>(x.tradeify==null)-(y.tradeify==null)||(x.tradeify!=null?x.tradeify-y.tradeify:(y.vol||0)-(x.vol||0)))
    :pins.filter(a=>wlMatch(a,q)).map(a=>PV.by[a]||{id:a});
  for(const m of P)G[m.group||m.tgroup?mpKey(m):wlGroup(m.id)].push({a:m.id,on:pins.indexOf(m.id)>=0});
  const row=r=>{const a=r.a,nm=pvIs(a)?pvLabel(a):a,fn=wlName(a);
    return'<div class="mpi" role="listitem">'+mkIcon(a,18)+'<span class="mpt"><b>'+esc(nm)+'</b>'+(fn&&fn!==nm?'<small>'+esc(fn)+'</small>':"")+'</span>'+
      (r.mine?'<span class="mpy">In your list</span>':'<button type="button" class="mpadd'+(r.on?" on":"")+'" data-mpadd="'+esc(a)+'" aria-pressed="'+!!r.on+'"'+(!r.on&&full?" disabled":"")+
        ' aria-label="'+(r.on?"Remove ":"Add ")+esc(nm)+(r.on?" from":" to")+' your markets">'+(r.on?"Added":"Add")+'</button>')+'</div>'};
  let h="",n=0;for(const [k,t] of WL_G){if(k==="week"||!G[k].length)continue;n+=G[k].length;h+='<p class="mpgh">'+esc(t)+' \u00b7 '+G[k].length+'</p>'+G[k].map(row).join("")}
  return(PV.old?'<p class="mpnote">'+esc(pvWhy({status:404}))+'.</p>':!PV.list?'<p class="mpnote">'+(PV.lerr?"Couldn\u2019t load every market: "+esc(PV.lerr):"Loading every market\u2026")+'</p>':"")+
    (full?'<p class="mpnote">Your list has 30 perps, the most it keeps. Remove one to add another.</p>':"")+
    (n?h:q?'<p class="mpnote">No market matches \u201c'+esc(MP.q)+'\u201d</p>':"")}
function mpPlace(){const d=MP.el;if(!d)return;const r=MP.at||{left:16,bottom:60,top:60},W=window.innerWidth||1200,H=window.innerHeight||800,w=Math.min(360,W-16);
  const below=H-r.bottom-14,above=r.top-14,up=below<300&&above>below,mh=Math.max(200,Math.min(560,up?above:below));
  d.style.width=w+"px";d.style.left=Math.max(8,Math.min(r.left,W-w-8))+"px";d.style.maxHeight=mh+"px";
  if(up){d.style.top="";d.style.bottom=(H-r.top+6)+"px"}else{d.style.bottom="";d.style.top=(r.bottom+6)+"px"}}
function mpOpen(btn){mpClose();MP.q="";const b=btn.getBoundingClientRect?btn.getBoundingClientRect():null;MP.at=b?{left:b.left,top:b.top,bottom:b.bottom}:null;
  const d=document.createElement("div");d.className="mpop";d.setAttribute("role","dialog");d.setAttribute("aria-label","Add markets");
  d.innerHTML='<div class="mph"><b>Add markets</b><span>What you add shows on every tab</span><button type="button" class="mpx" data-mpclose="1" title="Close" aria-label="Close"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M4.5 4.5l7 7M11.5 4.5l-7 7"/></svg></button></div>'+
    '<input type="search" class="mpq" data-mpq="1" placeholder="Find a market" aria-label="Find a market" autocomplete="off" spellcheck="false"><div class="mpb" role="list">'+mpBody()+'</div>';
  document.body.appendChild(d);MP.el=d;mpPlace();
  for(const o of document.querySelectorAll("[data-mpopen]"))o.setAttribute("aria-expanded","true");
  if(!PV.list||!PV.at)pvMarkets().then(()=>{pvKeep();mpRefresh()},()=>mpRefresh());
  const i=d.querySelector("[data-mpq]");try{i.focus()}catch(e){}}
function mpClose(back){if(!MP.el)return;MP.el.remove();MP.el=null;
  for(const o of document.querySelectorAll("[data-mpopen]"))o.setAttribute("aria-expanded","false");
  if(back){const o=document.querySelector("[data-mpopen]");if(o)try{o.focus()}catch(e){}}}
function mpRefresh(){const b=MP.el&&MP.el.querySelector(".mpb");if(!b)return;const y=b.scrollTop;b.innerHTML=mpBody();b.scrollTop=y}
function mpToggle(a){if(!pvIs(a))return;const L=pvPins(),i=L.indexOf(a);if(i>=0)L.splice(i,1);else{if(L.length>=30)return;L.push(a);pvAlias(a)}
  pvSetPins(L);pvKeep();mpRefresh();render();
  const b=MP.el&&MP.el.querySelector('[data-mpadd="'+a.replace(/"/g,"")+'"]');if(b)try{b.focus()}catch(e){}}
document.addEventListener("click",e=>{const t=e.target;if(!t||!t.closest)return;
  const o=t.closest("[data-mpopen]");if(o){e.preventDefault();e.stopPropagation();if(MP.el)mpClose();else mpOpen(o);return}
  if(!MP.el)return;if(!MP.el.contains(t)){mpClose();return}
  if(t.closest("[data-mpclose]")){mpClose(true);return}
  const b=t.closest("[data-mpadd]");if(b&&!b.disabled)mpToggle(b.dataset.mpadd)},true);
document.addEventListener("input",e=>{const t=e.target;if(MP.el&&t&&MP.el.contains(t)&&t.matches("[data-mpq]")){MP.q=t.value;if(MP.q&&!PV.list)pvMarkets().then(()=>{pvKeep();mpRefresh()},()=>mpRefresh());mpRefresh()}});
document.addEventListener("keydown",e=>{if(e.key==="Escape"&&MP.el&&MP.el.contains(e.target)){e.stopPropagation();if(MP.q){MP.q="";const i=MP.el.querySelector("[data-mpq]");if(i)i.value="";mpRefresh()}else mpClose(true)}},true);
window.addEventListener("resize",()=>{if(MP.el)mpClose()});

/* MARKET DESK CI3 (T-58): symbol search. MDX.openSearch(initialText) opens an mdDlg: search box + Clear, filter chips, rows (icon, symbol, name, badge, source).
   One symbol table (mdSymTable) is built from the app's real sources each time the dialog opens: the watchlist's cTrader markets, the Hyperliquid perps once the perps code
   has loaded its list (PV.list, never fetched per keystroke), and MDX.symSources (functions returning more rows: a future source just adds rows).
   Chips = the categories that have at least one row. Nothing runs while the dialog is closed except one click delegate (the symbol name on the chart) and the onLetter hook. */
/* the chips are the Markets card's own groups, in its order (WL_G: Indices, Commodities, Crypto, Stocks, Forex, More), found by its own wlGroup, so a market sits under the same name in both places */
const MDSS_BADGE={Forex:"FOREX",Crypto:"CRYPTO",Indices:"INDEX",Stocks:"STOCK",Commodities:"COMMODITY",More:"OTHER"},
  MDSS_CCY={EUR:"Euro",USD:"U.S. Dollar",GBP:"British Pound",JPY:"Japanese Yen",AUD:"Australian Dollar",CHF:"Swiss Franc",NZD:"New Zealand Dollar",CAD:"Canadian Dollar",XAU:"Gold",XAG:"Silver"},
  MDSS_NAME={US500:"S&P 500 Index",US100:"Nasdaq 100 Index",US30:"Dow Jones Industrial Average",DXY:"U.S. Dollar Currency Index",USOIL:"Crude Oil (WTI)",UKOIL:"Brent Crude Oil"},
  MDSS_MAX=60,MDSS_REC=8;
const MDSS={q:"",cat:"",act:0,list:[],T:[],raf:0,chips:""};
const mdSsOrder=()=>WL_G.filter(g=>g[0]!=="week").map(g=>g[1]);
function mdSymCat(a){const k=wlGroup(a),g=WL_G.find(x=>x[0]===k);return g?g[1]:"More"}
function mdSymName(a){if(MDSS_NAME[a])return MDSS_NAME[a];if(/^[A-Z]{6}$/.test(a)){const x=MDSS_CCY[a.slice(0,3)],y=MDSS_CCY[a.slice(3)];if(x&&y)return x+" / "+y}return a}
/* every symbol the app can open: {id, sym, name, cat, badge, src, icon, g (source group: cTrader 0, perps 1, others 2), o (order inside the source)} */
function mdSymTable(){const T=[];let o=0;
  for(const a of assets()){const cat=mdSymCat(a);T.push({id:a,sym:a,name:mdSymName(a),cat,badge:MDSS_BADGE[cat]||cat.toUpperCase(),src:"CFD",icon:"",g:0,o:o++})}
  /* perps: the perps code's own groups (pvType: Indices, Commodities, Crypto, Stocks, FX, More; FX is the Forex chip), its display name ("Nasdaq 100 perp") and its search words (NQ, US100, XAUUSD);
     inside a group the prop firm's markets come first in its order, then the list's own order (busiest first). The right-hand column says what the instrument is, never which exchange or firm (T-51). */
  /* a perp that is the same contract as one of his markets (pvCt: Nasdaq 100 = US100, gold = XAUUSD ...) is not listed: it is his market, already a row above (T-55; the one on the chart stays) */
  if(PV.list){let k=0;const A=assets();for(const m of PV.list)if(m&&m.id){const ct=pvCt(m.id);if(ct&&A.indexOf(ct)>=0&&m.id!==EX.sym)continue;const cat=mdSymCat(m.id),tk=String(m.coin).replace(/^.*:/,"").replace(/^k(?=[A-Z])/,"");
    T.push({id:m.id,sym:mkName(m.id),name:(m.dex?pvLabel(m.id):tk)+" perpetual",cat,badge:MDSS_BADGE[cat]||cat.toUpperCase(),src:"Perp",icon:"",key:tk,find:String(m.find||""),g:1,o:m.tradeify!=null?m.tradeify:1000+k++})}}
  for(const f of MDX.symSources||[]){try{for(const r of f()||[])if(r&&r.id&&r.cat)T.push(Object.assign({sym:r.id,name:"",badge:MDSS_BADGE[r.cat]||String(r.cat).toUpperCase(),src:"",icon:"",g:2,o:o++},r))}catch(e){}}
  return T}
const mdSymAn=c=>c>="a"&&c<="z"||c>="0"&&c<="9";
/* 0 exact symbol, 1 symbol prefix, 2 prefix of a word in the name, 3 inside the symbol, 4 inside the name; -1 no match */
function mdSymScore(r,q,qn){const s=r._s||(r._s=String(r.sym).toLowerCase()),sn=r._sn||(r._sn=s.replace(/[^a-z0-9]/g,"")),n=r._n||(r._n=String(r.name||"").toLowerCase()),k=r._k||(r._k=String(r.key||"").toLowerCase());
  if(s===q||(qn&&(sn===qn||k===qn)))return 0;if(s.indexOf(q)===0||(qn&&(sn.indexOf(qn)===0||(k&&k.indexOf(qn)===0))))return 1;
  let i=n.indexOf(q),sub=false;while(i>=0){if(i===0||!mdSymAn(n.charAt(i-1)))return 2;sub=true;i=n.indexOf(q,i+1)}
  const f=r._f||(r._f=" "+String(r.find||"").toLowerCase());if(f.length>1&&f.indexOf(" "+q)>=0)return 2;/* a search word of the perps list (NQ, US100, XAUUSD) */
  if(s.indexOf(q)>=0||(qn&&sn.indexOf(qn)>=0))return 3;return sub?4:-1}
/* the rows matching q (case-insensitive), best first; cat "" = all categories. One pass over the table, then one sort of the matches. */
function mdSymFind(T,q,cat){q=String(q||"").trim().toLowerCase();const qn=q.replace(/[^a-z0-9]/g,""),R=[];
  for(const r of T){if(cat&&r.cat!==cat)continue;if(!q){R.push([0,r]);continue}const k=mdSymScore(r,q,qn);if(k>=0)R.push([k,r])}
  R.sort((a,b)=>a[0]-b[0]||a[1].g-b[1].g||a[1].o-b[1].o);return R.map(x=>x[1])}
/* the typed letters in bold: at the start of a word when there is one, else the first match */
function mdSymHl(t,q){t=String(t);q=String(q||"").trim().toLowerCase();if(!q)return esc(t);const l=t.toLowerCase();let i=l.indexOf(q),at=-1;const f=i;
  while(i>=0){if(i===0||!mdSymAn(l.charAt(i-1))){at=i;break}i=l.indexOf(q,i+1)}if(at<0)at=f;if(at<0)return esc(t);
  return esc(t.slice(0,at))+"<mark>"+esc(t.slice(at,at+q.length))+"</mark>"+esc(t.slice(at+q.length))}
function mdSymRecent(){try{const v=JSON.parse(localStorage.getItem("mdSymRecent")||"[]");return Array.isArray(v)?v.filter(x=>typeof x==="string").slice(0,MDSS_REC):[]}catch(e){return[]}}
function mdSymNote(id){if(typeof id!=="string"||!id)return;const L=mdSymRecent().filter(x=>x!==id);L.unshift(id);try{localStorage.setItem("mdSymRecent",JSON.stringify(L.slice(0,MDSS_REC)))}catch(e){}}
const mdSsCats=T=>{const have=new Set(T.map(r=>r.cat)),L=mdSsOrder().filter(c=>have.has(c));for(const r of T)if(L.indexOf(r.cat)<0)L.push(r.cat);return L};
const mdSsIco=r=>r.icon||mkIcon(r.id,28);/* the one icon function (T-51) */
function mdSsRow(r,i,q){return'<div class="ssr'+(i===MDSS.act?" sso":"")+'" role="option" aria-selected="'+(i===MDSS.act)+'" data-i="'+i+'"><span class="ssi">'+mdSsIco(r)+'</span><span class="ssm"><span class="sst">'+mdSymHl(r.sym,q)+
    '</span><span class="ssd"><span class="ssnm">'+mdSymHl(r.name||"",q)+'</span><span class="ssbd">'+esc(r.badge||"")+'</span></span></span><span class="sss">'+esc(r.src||"")+'</span></div>'}
/* typed: the ranked matches. Empty box: Recent; with a chip on, the chip's own symbols follow (so a chip never opens on an empty list) */
function mdSsRows(){const q=MDSS.q.trim();let L,rc=0,hd="";
  if(q)L=mdSymFind(MDSS.T,q,MDSS.cat).slice(0,MDSS_MAX);
  else{const by={},seen=new Set();for(const r of MDSS.T)by[r.id]=r;L=mdSymRecent().map(id=>by[id]).filter(r=>r&&(!MDSS.cat||r.cat===MDSS.cat));rc=L.length;L.forEach(r=>seen.add(r.id));
    if(MDSS.cat){hd=MDSS.cat;L=L.concat(mdSymFind(MDSS.T,"",MDSS.cat).filter(r=>!seen.has(r.id)).slice(0,MDSS_MAX))}}
  MDSS.list=L;if(MDSS.act>=L.length)MDSS.act=Math.max(0,L.length-1);
  if(!L.length)return q?'<div class="ssn">No symbols match "'+esc(q)+'"</div>':'<div class="ssn">No recent symbols. Type a symbol or a name.</div>';
  let h="";L.forEach((r,i)=>{if(!q&&i===0&&rc)h+='<div class="ssk">Recent</div>';if(!q&&i===rc&&hd)h+='<div class="ssk">'+esc(hd)+'</div>';h+=mdSsRow(r,i,q)});return h}
function mdSsChips(){const L=mdSsCats(MDSS.T),h='<button type="button" class="ssch" data-cat="" aria-pressed="'+(!MDSS.cat)+'">All</button>'+L.map(c=>'<button type="button" class="ssch" data-cat="'+esc(c)+'" aria-pressed="'+(MDSS.cat===c)+'">'+esc(c)+'</button>').join("");return h}
function mdSsDraw(){const el=mdDlg.el();if(!el||mdDlg.owner()!=="ss")return;const l=el.querySelector(".ssl"),cl=el.querySelector(".ssx"),q=el.querySelector(".ssq");if(MDSS.raf){cancelAnimationFrame(MDSS.raf);MDSS.raf=0}
  if(l){l.innerHTML=mdSsRows();l.scrollTop=0}if(cl)cl.hidden=!(q&&q.value)}
function mdSsChipUi(){const el=mdDlg.el();if(!el)return;const c=el.querySelector(".ssc");if(c)c.innerHTML=mdSsChips()}
function mdSsAct(i){const el=mdDlg.el();if(!el||!MDSS.list.length)return;i=Math.max(0,Math.min(MDSS.list.length-1,i));const l=el.querySelector(".ssl"),o=l.querySelector(".ssr.sso"),n=l.querySelector('.ssr[data-i="'+i+'"]');MDSS.act=i;if(o===n)return;
  if(o){o.classList.remove("sso");o.setAttribute("aria-selected","false")}if(n){n.classList.add("sso");n.setAttribute("aria-selected","true");if(n.scrollIntoView)n.scrollIntoView({block:"nearest"})}}
/* open a row: the same path as a click on its MARKETS row (data-exsym, the page's own delegate) */
function mdSsPick(r){if(!r)return;mdSymNote(r.id);mdDlg.close("pick");if(typeof r.open==="function"){r.open(r);return}
  const b=document.createElement("button");b.type="button";b.dataset.exsym=r.id;b.hidden=true;document.body.appendChild(b);b.click();b.remove()}
function mdSsKey(e){if(mdDlg.owner()!=="ss"||e.isComposing)return;const k=e.key,t=e.target,chip=t&&t.classList&&t.classList.contains("ssch"),btn=t&&t.tagName==="BUTTON";
  if(k.length===1&&k!==" "&&!e.metaKey&&!e.ctrlKey&&!e.altKey&&t&&t.tagName!=="INPUT"){const q=mdDlg.el().querySelector(".ssq");if(q)q.focus();return}/* a letter typed while a chip has focus goes to the box (the browser then types it there) */
  if(k==="ArrowDown"||k==="ArrowUp"){e.preventDefault();mdSsAct(MDSS.act+(k==="ArrowDown"?1:-1));return}
  if(k==="Enter"&&!btn){e.preventDefault();mdSsPick(MDSS.list[MDSS.act]);return}
  if(chip&&(k==="ArrowLeft"||k==="ArrowRight")){e.preventDefault();const c=[...mdDlg.el().querySelectorAll(".ssch")],i=c.indexOf(t),n=c[Math.max(0,Math.min(c.length-1,i+(k==="ArrowRight"?1:-1)))];if(n&&n!==t){n.click();const m=mdDlg.el().querySelector('.ssch[data-cat="'+n.dataset.cat+'"]');if(m)m.focus()}}}
function mdSsClosed(){removeEventListener("keydown",mdSsKey,true);if(MDSS.raf){cancelAnimationFrame(MDSS.raf);MDSS.raf=0}MDSS.list=[];MDSS.T=[]}
/* the perps list joins when the perps code has it: asks once if nothing is loading, else waits (at most ~6 s) for the fetch the page already started */
function mdSsPerps(n){if(PV.list||mdDlg.owner()!=="ss")return;const merge=()=>{if(PV.list&&mdDlg.owner()==="ss"){MDSS.T=mdSymTable();mdSsChipUi();mdSsDraw()}};
  if(PV.busy){if(n<20)setTimeout(()=>{if(PV.list)merge();else mdSsPerps(n+1)},300);return}
  if(typeof pvMarkets==="function")pvMarkets().then(merge).catch(()=>{})}
MDX.symTable=mdSymTable;MDX.symFind=mdSymFind;MDX.symSources=[];MDX.ss={st:MDSS,cats:mdSsCats};/* the tests reach the dialog state through MDX (the consts are block-scoped) */
MDX.openSearch=function(init){if(S.view!=="exec")return false;mdMenu.close("dlg");MDSS.T=mdSymTable();MDSS.q=String(init==null?"":init);MDSS.cat="";MDSS.act=0;
  const body=document.createElement("div");body.className="ssb";
  body.innerHTML='<div class="ssh"><svg class="ssg" viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/></svg>'+
    '<input class="ssq" type="text" autofocus autocomplete="off" spellcheck="false" autocapitalize="off" placeholder="Search symbol or name" aria-label="Search symbol or name"><button type="button" class="ssx" hidden>Clear</button></div>'+
    '<div class="ssc" role="group" aria-label="Filter by type">'+mdSsChips()+'</div><div class="ssl" role="listbox" aria-label="Symbols"></div>';
  const el=mdDlg.open({title:"Symbol search",body,w:640,owner:"ss",onClose:mdSsClosed});el.classList.add("mdss");
  const q=el.querySelector(".ssq"),sched=()=>{if(!MDSS.raf)MDSS.raf=requestAnimationFrame(()=>{MDSS.raf=0;mdSsDraw()})};
  q.value=MDSS.q;try{q.setSelectionRange(q.value.length,q.value.length)}catch(e){}
  q.addEventListener("input",()=>{MDSS.q=q.value;MDSS.act=0;el.querySelector(".ssx").hidden=!q.value;sched()});
  el.querySelector(".ssx").addEventListener("click",()=>{q.value="";MDSS.q="";MDSS.act=0;mdSsDraw();q.focus()});
  el.querySelector(".ssc").addEventListener("click",e=>{const b=e.target.closest(".ssch");if(!b)return;MDSS.cat=b.dataset.cat;MDSS.act=0;mdSsChipUi();mdSsDraw();const m=el.querySelector('.ssch[data-cat="'+b.dataset.cat+'"]');if(e.detail===0){if(m)m.focus()}else q.focus()});
  const l=el.querySelector(".ssl");
  l.addEventListener("click",e=>{const r=e.target.closest(".ssr");if(r)mdSsPick(MDSS.list[+r.dataset.i])});
  l.addEventListener("mouseover",e=>{const r=e.target.closest&&e.target.closest(".ssr");if(r&&+r.dataset.i!==MDSS.act)mdSsAct(+r.dataset.i)});
  addEventListener("keydown",mdSsKey,true);
  mdSsDraw();/* the perps list joins as soon as the perps code has it (its own fetch and cache, once per open at most) */
  mdSsPerps(0);
  return el};
mdKeys.onLetter((e,ch)=>{if(mdDlg.isOpen())return;if(MDX.openSearch(ch))e.preventDefault()});/* the letter is the first character of the search; the page's own f, l, s never get here */
/* the legend's symbol name: listeners on the legend element itself (bound once, when exLegend first finds it), nothing on document. The name button is re-made on every
   live tick, so a mouse press opens search on pointerdown (a click that straddles a redraw would be lost); the click that follows is swallowed, and a keyboard
   activation (click with detail 0) still works. */
function mdSsBind(el){if(el&&!el.__mdss){el.__mdss=1;const hit=e=>{const t=e.target;return t&&t.closest&&t.closest("[data-mdss]")&&S.view==="exec"&&!mdDlg.isOpen()};
  el.addEventListener("pointerdown",e=>{if(e.button||!hit(e))return;e.preventDefault();MDX.openSearch("");const end=()=>{removeEventListener("click",sw,true);clearTimeout(tm)},sw=ev=>{ev.stopPropagation();ev.preventDefault();end()},tm=setTimeout(end,600);addEventListener("click",sw,true)});
  el.addEventListener("click",e=>{if(e.detail===0&&hit(e)){e.preventDefault();MDX.openSearch("")}})}return el}

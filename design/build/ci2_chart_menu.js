/* MARKET DESK CI2 (T-58): the Chart tab's right-click menu, price alerts, planned orders (risk reward positions), vertical cursor lock, table view,
   object tree, chart templates, "Remove N indicators", chart settings. One block; it uses the CI1 shared pieces (mdMenu, mdDlg, mdKeys, exAt, exPxFmt, drwPatch).
   Nothing here runs per frame or per pointer move except: (1) the existing drawing render loop calls drwRender, which now also redraws the alert / vertical-line
   overlay when its own key changed (one string compare otherwise), (2) one crosshair subscription that stores the last pointer point (one assignment).
   No order, no broker, no network: "orders" are planned long / short positions placed with the risk reward tool's own defaults. */
const mdCurName=()=>mkName(EX.sym);/* every market printed as text goes through mkName (T-53): "Nasdaq 100", "BTC-PERP", never "HL:xyz:XYZ100" */
let mdCpt=null,mdChFor=null,mdOv=null,mdOvK="",mdOvKv="",mdOvKp="",mdAV=0;
let mdVLc=(()=>{try{const v=JSON.parse(localStorage.getItem("mdVLock")||"{}");return v&&typeof v==="object"?v:{}}catch(e){return{}}})();
const mdPress=(el,on)=>{el.setAttribute("aria-pressed",on?"true":"false");el.classList.toggle("on",!!on)};
/* ---- undo for the things the position / drawing history does not hold (alerts, Remove indicators): one entry on the same stack, ⌘Z pops it ---- */
function mdUndoPush(fn){DK.hist.push({id:"__md",kind:null,before:null,mdRestore:fn});if(DK.hist.length>80)DK.hist.shift()}
const mdUndo0=dkUndo;dkUndo=function(){const h=DK.hist[DK.hist.length-1];if(h&&h.mdRestore){DK.hist.pop();try{h.mdRestore()}catch(e){}dkUndoMsg("Undone");return}const r=mdUndo0.apply(this,arguments);exBpLive();return r};
/* ---- the cursor: price and bar under the last crosshair point (plot only); else the last close ---- */
function mdCur(){const H=DRW.hosts.ex;if(!H||!H.a.ok()||!EX.series)return null;let p=null,x=null;
  if(mdCpt&&mdCpt.x>=0&&mdCpt.y>=0&&mdCpt.x<(EX.w||1e9)&&mdCpt.y<(EX.h||1e9)){try{const v=EX.series.coordinateToPrice(mdCpt.y);if(v!=null&&isFinite(v)){p=dkRd(EX.sym,v);x=mdCpt.x}}catch(e){}}
  if(p==null){p=exLastPx();if(p==null)return null;p=dkRd(EX.sym,p)}return{price:p,x}}
const mdIdle=()=>{const H=DRW.hosts.ex;return!!(H&&H.a.ok()&&EX.bars.length&&!H.tool&&!H.draft&&!H.drag&&!H.place&&!EX.rpPick)};
/* ---- alerts: settings/chart "alerts" [{id,sym,price,label,did,at}]; stored and drawn, no notification ---- */
const mdAlerts=()=>{const a=CHS&&typeof CHS==="object"?CHS.alerts:null;return Array.isArray(a)?a:[]};
function mdAlertsSet(L){if(!CHS||typeof CHS!=="object")CHS={};CHS.alerts=L;chsSave();mdAV++;mdOvRefresh()}
function mdOvRefresh(){mdOvK=mdOvKv=mdOvKp="";const H=DRW.hosts.ex;if(H){try{drwRender(H,true)}catch(e){}}if(typeof exDrwLive==="function")try{exDrwLive(true)}catch(e){}}
MDX.addAlert=function(o){o=o||{};const sym=o.sym||EX.sym,price=+o.price;if(!sym||!isFinite(price)){toast("Enter a price for the alert");return null}
  const a={id:"al"+Date.now().toString(36)+Math.random().toString(36).slice(2,5),sym,price:dkRd(sym,price),label:String(o.label||"").slice(0,60),did:o.did||null,at:Date.now()};
  const before=mdAlerts().slice();mdAlertsSet(before.concat([a]));mdUndoPush(()=>mdAlertsSet(before));
  toast("Alert set on "+mkName(sym)+" at "+(sym===EX.sym?exPxFmt(a.price):dkP(sym,a.price))+" \u00b7 \u2318Z undoes");return a};
function mdAlertEdit(id,price,label){const L=mdAlerts().slice(),i=L.findIndex(a=>a.id===id);if(i<0)return null;const before=mdAlerts().slice();
  L[i]=Object.assign({},L[i],{price:dkRd(L[i].sym,price),label:String(label||"").slice(0,60)});mdAlertsSet(L);mdUndoPush(()=>mdAlertsSet(before));toast("Alert updated \u00b7 \u2318Z undoes");return L[i]}
function mdAlertRemove(id){const before=mdAlerts().slice(),L=before.filter(a=>a.id!==id);if(L.length===before.length)return;mdAlertsSet(L);mdUndoPush(()=>mdAlertsSet(before));toast("Alert removed \u00b7 \u2318Z undoes")}
/* a small form dialog: fields [{k,label,type,value,step,max}], buttons; submit(values) returns an error text to keep the dialog open, or "" */
function mdForm(o){const b=document.createElement("form");b.className="mdfm";b.noValidate=true;
  b.innerHTML=(o.pre||"")+o.fields.map(f=>'<label class="mdfl"><span>'+esc(f.label)+'</span><input type="'+(f.type||"text")+'" data-mdf="'+f.k+'"'+(f.step?' step="'+f.step+'"':"")+(f.max?' maxlength="'+f.max+'"':"")+' value="'+esc(f.value==null?"":String(f.value))+'"'+(f.auto?" autofocus":"")+' autocomplete="off"></label>').join("")+
    '<p class="mdfe" data-mdf="err" hidden></p><div class="mdfa"><button type="button" class="btn sm" data-mdf="cancel">Cancel</button><button type="submit" class="btn sm pri" data-mdf="ok">'+esc(o.ok||"OK")+'</button></div>';
  const val=()=>{const v={};b.querySelectorAll("input[data-mdf]").forEach(i=>{v[i.dataset.mdf]=i.value});return v};
  b.addEventListener("submit",e=>{e.preventDefault();const err=o.submit(val());const p=b.querySelector('[data-mdf="err"]');if(err){p.textContent=err;p.hidden=false;return}mdDlg.close("done")});
  b.addEventListener("click",e=>{const c=e.target.closest&&e.target.closest('[data-mdf="cancel"]');if(c)mdDlg.close("cancel")});
  mdDlg.open({title:o.title,body:b,w:o.w||380,owner:o.owner||"form"});if(o.onOpen)o.onOpen(b);return b}
function mdAlertDlg(o){const id=o.id,st=Math.pow(10,-dkDec(EX.sym));
  mdForm({title:id?"Edit alert on "+mdCurName():"Add alert on "+mdCurName(),owner:"alert",ok:id?"Save":"Create",fields:[{k:"price",label:"Price",type:"number",step:st,value:dkP(EX.sym,o.price),auto:true},{k:"label",label:"Label (optional)",value:o.label||"",max:60}],
    submit:v=>{const p=parseFloat(v.price);if(!isFinite(p)||p<=0)return"Enter a price for the alert.";if(id)mdAlertEdit(id,p,v.label);else MDX.addAlert({sym:EX.sym,price:p,label:v.label,did:o.did||null});return""}})}
/* ---- the overlay: alert lines with a bell label at the right edge, and the locked vertical line; redrawn from the existing drawing render loop ---- */
const mdWrapRender=drwRender;
/* this runs on every animation frame (the Chart tab's render loop), so it costs a few comparisons and nothing else while the chart, the alerts and the lock are unchanged */
let mdSk,mdSa,mdSl,mdSp;
drwRender=function(H,force){mdWrapRender(H,force);if(H.id!=="ex")return;const al=CHS.alerts;if(!force&&H.key===mdSk&&mdAV===mdSa&&al===mdSl&&EX.rpPick===mdSp&&EX.chart===mdChFor&&(!mdOv||mdOv.parentNode===EX.box))return;mdSk=H.key;mdSa=mdAV;mdSl=al;mdSp=EX.rpPick;try{mdOvDraw(H,force)}catch(e){}};
function mdOvEl(){if(mdOv&&mdOv.parentNode===EX.box)return mdOv;if(!EX.box)return null;const s=document.createElementNS("http://www.w3.org/2000/svg","svg");s.setAttribute("class","mdov");
  s.style.cssText="position:absolute;left:0;top:0;pointer-events:none;overflow:hidden;z-index:3;width:calc(100% - 60px);height:calc(100% - 28px)";
  s.addEventListener("click",mdOvClick);s.addEventListener("contextmenu",mdOvClick);EX.box.appendChild(s);mdOv=s;mdOvK=mdOvKv=mdOvKp="";return s}
function mdOvDraw(H,force){const ch=EX.chart;if(ch&&mdChFor!==ch){mdChFor=ch;mdCpt=null;ch.subscribeCrosshairMove(pr=>{mdCpt=pr&&pr.point?pr.point:null})}
  const al=mdAlerts(),vl=mdVLc[EX.sym];
  if(!al.length&&vl==null){if(mdOv&&mdOv.firstChild){mdOv.innerHTML="";mdOv.__g=null;mdOvK=mdOvKv=mdOvKp=""}return}
  /* Three keys, so a pan, a zoom or a drag redraws only what moved. H.key's fields: 0 width, 1 height, 2-3 visible range, 4-5 the price scale at the last close, 6 symbol, 7 step, 8 bar count, 9-11 last close / high / low,
     12 DRW.ver (every drawing change), 13 DRW.hide, then selection / tool / draft / hover (every drag frame). The alert lines are built once per set of alerts, width and height (ks); a price-scale change (pan, zoom, new
     candle) only moves them with one transform each (kp); the locked vertical line follows the time range (kv). None of it depends on the drawings. */
  /* while a drawing is being drawn or dragged the chart cannot pan or zoom, so nothing this overlay draws can have moved: skip the key work on those frames (the next render after the drag ends compares as usual) */
  /* The price scale can still move then (a live tick rescales it), so the alert lines keep their one cheap job: when the price-scale key changed, move them (transforms only, nothing rebuilt). */
  if(!force&&(H.drag||H.draft||H.place)&&mdOv&&mdOv.parentNode===EX.box&&mdOv.__g&&mdOvK){if(al.length){const f=String(H.key).split("|",12),p=f.slice(4,6).join("|")+"|"+f.slice(9,12).join("|");
      if(p!==mdOvKp){const G=drwGeo(H);if(G){mdOvKp=p;mdOvY(mdOv,G,al.filter(a=>a.sym===G.sym))}}}return}
  const gk=String(H.key).split("|"),cm="|"+gk[13]+"|"+(H.tool?1:0)+(EX.rpPick?1:0)+"|"+mdAV+"|"+EX.sym,ks=gk[0]+"|"+gk[1]+cm,kp=gk.slice(4,6).join("|")+"|"+gk.slice(9,12).join("|"),kv=gk.slice(0,12).join("|")+cm+"|"+vl;
  if(!force&&ks===mdOvK&&kp===mdOvKp&&kv===mdOvKv&&mdOv&&mdOv.parentNode===EX.box)return;
  const G=drwGeo(H),el=mdOvEl();if(!el)return;if(!G){el.innerHTML="";el.__g=null;mdOvK=mdOvKv=mdOvKp="";return}
  if(!el.__g||!el.firstChild){el.innerHTML='<g class="mdgv"></g><g class="mdga"></g>';el.__g=[el.firstChild,el.lastChild];mdOvK=mdOvKv=mdOvKp=""}
  const W=G.W,Hh=G.H,pe=H.tool||EX.rpPick?"none":"stroke",A=al.filter(a=>a.sym===G.sym);
  if(force||kv!==mdOvKv){let s="";mdOvKv=kv;
    if(vl!=null){const x=G.X(vl);if(x!=null&&x>=-1&&x<=W+1){const t=exCrossTime(vl),w=t.length*6.4+12;s+='<g class="mdvl"><line x1="'+x+'" x2="'+x+'" y1="0" y2="'+Hh+'" stroke-width="1" stroke-dasharray="5 4" style="stroke:var(--mut)"/>'+
      '<rect x="'+Math.max(0,Math.min(W-w,x-w/2))+'" y="'+(Hh-20)+'" width="'+w+'" height="18" rx="3" style="fill:var(--card);stroke:var(--line2)"/><text x="'+(Math.max(0,Math.min(W-w,x-w/2))+6)+'" y="'+(Hh-7)+'" font-size="11" style="fill:var(--ink2)">'+esc(t)+'</text></g>'}}
    el.__g[0].innerHTML=s}
  let built=false;
  if(force||ks!==mdOvK){let s="";mdOvK=ks;built=true;/* each alert is drawn at y = 0 inside its own group; the group's transform puts it on its price */
    for(const a of A){const lb=(a.label?String(a.label).slice(0,18)+"  ":"")+exPxFmt(a.price),w=lb.length*6.6+30,x0=W-w-6,i=esc(a.id);
      s+='<g class="mdal" data-aid="'+i+'"><line x1="0" x2="'+W+'" y1="0" y2="0" stroke-width="1" stroke-dasharray="6 4" style="stroke:var(--acc)"/>'+
        '<line data-aid="'+i+'" x1="0" x2="'+W+'" y1="0" y2="0" stroke="transparent" stroke-width="10" style="pointer-events:'+pe+';cursor:pointer"/>'+
        '<g data-aid="'+i+'" style="pointer-events:'+(pe==="none"?"none":"all")+';cursor:pointer"><rect x="'+x0+'" y="-10" width="'+w+'" height="20" rx="4" style="fill:var(--card);stroke:var(--acc)"/>'+
        '<path transform="translate('+(x0+5)+',-8)" d="'+mdIcons.bell+'" fill="none" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round" style="stroke:var(--acc)"/>'+
        '<text x="'+(x0+24)+'" y="4" font-size="12" style="fill:var(--ink)">'+esc(lb)+'</text><title>Alert'+(a.label?": "+esc(a.label):"")+' \u00b7 click to edit or remove</title></g></g>'}
    el.__g[1].innerHTML=s}
  if(built||force||kp!==mdOvKp){mdOvKp=kp;mdOvY(el,G,A)}}
/* puts each built alert line on its price (or hides it when off the plot); A = this symbol's alerts in the order they were built */
function mdOvY(el,G,A){const gs=el.__g[1].children,Hh=G.H;for(let n=0;n<gs.length&&n<A.length;n++){const y=G.Y(+A[n].price),g=gs[n];if(y==null||y<-2||y>Hh+2){if(g.getAttribute("display")!=="none")g.setAttribute("display","none")}else{if(g.hasAttribute("display"))g.removeAttribute("display");g.setAttribute("transform","translate(0 "+y+")")}}}
function mdOvClick(e){const t=e.target&&e.target.closest?e.target.closest("[data-aid]"):null;if(!t)return;const a=mdAlerts().find(x=>x.id===t.dataset.aid);if(!a)return;e.preventDefault();e.stopPropagation();mdAlertMenu(a,e.clientX,e.clientY)}
function mdAlertMenu(a,x,y){mdMenu.open({x,y,owner:"alert",items:[
  {id:"edit",label:"Edit alert\u2026",icon:"bell",act:()=>mdAlertDlg({id:a.id,price:a.price,label:a.label,did:a.did})},
  {id:"rm",label:"Remove alert",icon:"trash",danger:true,act:()=>mdAlertRemove(a.id)}]})}
/* ---- planned orders: a planned long / short with the risk reward tool's own click defaults (1.5 x the recent candle size, 2R); never an order ---- */
function mdPlace(dir,o,at){const H=DRW.hosts.ex;if(!H||!H.a.ok()||H.tool||H.draft||H.drag||H.place)return null;const G=drwGeo(H);if(!G)return null;const sym=G.sym;
  const entry=dkRd(sym,o.entry);let sl=o.sl,tp=o.tp;
  if(sl==null||tp==null){const r=1.5*drwAtr(G);if(!(r>0)){toast("No candles to size the stop from");return null}if(sl==null)sl=dkRd(sym,entry-dir*r);if(tp==null)tp=dkRd(sym,entry+dir*2*r)}
  const t0=at&&at.x!=null?G.T(at.x,true):G.b[G.b.length-1].time,id=drwId("p");dkSnap(id);
  dkPut({id,sym,dir,t:t0,week:dkWeekOf(t0),entry,sl:dkRd(sym,sl),tp:dkRd(sym,tp),rp:"",exitMode:"auto",exitPrice:"",setup:"",grade:"",mist:[],note:"",made:Date.now()});dkKeepRes(DK.pos[id]);drwSel(H,id);exBpLive();
  H.a.toast("Planned "+(dir>0?"long":"short")+" at "+exPxFmt(entry),true);return DK.pos[id]}
function mdOrderDlg(price,at){const st=Math.pow(10,-dkDec(EX.sym));let dir=0;
  const pre='<div class="mdfs" role="group" aria-label="Side"><button type="button" class="btn sm" data-mdf="buy" aria-pressed="false">Buy</button><button type="button" class="btn sm" data-mdf="sell" aria-pressed="false">Sell</button></div>';
  const f=mdForm({title:"Add order on "+mdCurName(),owner:"order",ok:"Place",pre,w:400,fields:[{k:"entry",label:"Entry",type:"number",step:st,value:dkP(EX.sym,price)},{k:"sl",label:"Stop",type:"number",step:st,value:""},{k:"tp",label:"Target",type:"number",step:st,value:""}],
    submit:v=>{if(!dir)return"Pick Buy or Sell first.";const e=parseFloat(v.entry),s=parseFloat(v.sl),t=parseFloat(v.tp),L=dir>0;
      if(!isFinite(e)||e<=0)return"Enter the entry price.";if(!isFinite(s))return"Enter a stop.";if(!isFinite(t))return"Enter a target (or pick 1R to 3R).";
      if(!((dkRd(EX.sym,e)-dkRd(EX.sym,s))*dir>0))return"The stop has to be "+(L?"below":"above")+" the entry on a "+(L?"long":"short");
      if(!((dkRd(EX.sym,t)-dkRd(EX.sym,e))*dir>0))return"The target has to be "+(L?"above":"below")+" the entry on a "+(L?"long":"short");
      const p=mdPlace(dir,{entry:e,sl:s,tp:t},at);return p?"":"Couldn't place it on this chart."}});
  const ok=f.querySelector('[data-mdf="ok"]'),inp=k=>f.querySelector('[data-mdf="'+k+'"]'),acts=f.querySelector(".mdfa");ok.disabled=true;
  const rq=document.createElement("div");rq.className="mdfr";rq.setAttribute("role","group");rq.setAttribute("aria-label","Target at");rq.innerHTML='<span>Target at</span>'+[1,1.5,2,3].map(m=>'<button type="button" class="btn sm" data-mdr="'+m+'" aria-pressed="false">'+m+'R</button>').join("");f.insertBefore(rq,f.querySelector('[data-mdf="err"]'));
  const pick=d=>{dir=d;mdPress(inp("buy"),d>0);mdPress(inp("sell"),d<0);ok.disabled=false;const e=parseFloat(inp("entry").value);const H=DRW.hosts.ex,G=H&&drwGeo(H);
    if(G&&isFinite(e)){const r=1.5*drwAtr(G);if(r>0){const s=inp("sl"),t=inp("tp");if(s.dataset.u!=="1")s.value=dkP(EX.sym,e-d*r);if(t.dataset.u!=="1")t.value=dkP(EX.sym,e+d*2*r)}}};
  f.addEventListener("click",e=>{const b=e.target.closest&&e.target.closest("button");if(!b)return;if(b.dataset.mdf==="buy")pick(1);else if(b.dataset.mdf==="sell")pick(-1);
    else if(b.dataset.mdr){const e0=parseFloat(inp("entry").value),s0=parseFloat(inp("sl").value);if(!dir||!isFinite(e0)||!isFinite(s0)||!((e0-s0)*dir>0)){const p=f.querySelector('[data-mdf="err"]');p.textContent=dir?"Set a stop on the right side first.":"Pick Buy or Sell first.";p.hidden=false;return}
      inp("tp").value=dkP(EX.sym,e0+dir*(+b.dataset.mdr)*Math.abs(e0-s0));inp("tp").dataset.u="1";f.querySelectorAll("[data-mdr]").forEach(x=>mdPress(x,x===b))}});
  f.addEventListener("input",e=>{const t=e.target;if(t.dataset&&(t.dataset.mdf==="sl"||t.dataset.mdf==="tp"))t.dataset.u="1";if(t.dataset&&t.dataset.mdf==="tp")f.querySelectorAll("[data-mdr]").forEach(x=>mdPress(x,false))});return f}
/* ---- vertical cursor line, locked by time (per symbol, localStorage mdVLock) ---- */
function mdVLockToggle(at){const sym=EX.sym;if(mdVLc[sym]!=null){delete mdVLc[sym];toast("Vertical cursor line unlocked")}else{const H=DRW.hosts.ex,G=H&&drwGeo(H);if(!G)return;const t=at&&at.x!=null?G.T(at.x,true):G.b[G.b.length-1].time;mdVLc[sym]=t;toast("Vertical cursor line locked at "+exCrossTime(t))}
  try{localStorage.setItem("mdVLock",JSON.stringify(mdVLc))}catch(e){}mdAV++;mdOvRefresh()}
/* ---- table view: the visible candles, newest first, windowed (60 rows in the page at a time) ---- */
MDX.tableView=function(){if(!EX.chart||!EX.bars.length){toast("No candles to list");return}
  const n=EX.bars.length,r=EX.chart.timeScale().getVisibleLogicalRange(),lo=Math.max(0,Math.ceil(r?r.from:0)),hi=Math.min(n-1,Math.floor(r?r.to:n-1)),N=Math.max(0,hi-lo+1),RH=24,WIN=60;
  const B=EX.bars,cell=v=>'<span>'+esc(exPxFmt(v))+'</span>';
  const root=document.createElement("div");root.className="mdtv";root.dataset.n=N;
  root.innerHTML='<div class="mdtr mdth" role="row"><span>Time (ET)</span><span>Open</span><span>High</span><span>Low</span><span>Close</span></div><div class="mdts" tabindex="0" role="table" aria-label="Visible candles, newest first"><div class="mdtp" style="height:'+(N*RH)+'px"><div class="mdtw"></div></div></div><p class="mdtn">'+N+' candle'+(N===1?"":"s")+' in view \u00b7 '+esc(mdCurName())+' \u00b7 '+esc(EX_TF[EX.tf][0])+'</p>';
  const sc=root.querySelector(".mdts"),win=root.querySelector(".mdtw");let raf=0,from=-1;
  const paint=()=>{raf=0;const a=Math.max(0,Math.min(Math.max(0,N-WIN),Math.floor(sc.scrollTop/RH)-6));if(a===from)return;from=a;let h="";for(let i=a;i<Math.min(N,a+WIN);i++){const b=B[hi-i];h+='<div class="mdtr" role="row" style="height:'+RH+'px"><span>'+esc(exCrossTime(b.time))+'</span>'+cell(b.open)+cell(b.high)+cell(b.low)+cell(b.close)+'</div>'}win.style.transform="translateY("+(a*RH)+"px)";win.innerHTML=h};
  sc.addEventListener("scroll",()=>{if(!raf)raf=requestAnimationFrame(paint)});mdDlg.open({title:"Table view \u00b7 "+mdCurName(),body:root,w:620,owner:"table"});paint();return root};
/* ---- object tree: the Drawings tab of the right panel, with show / hide, lock and delete on every row, and the alerts ---- */
MDX.objectTree=function(){if(S.view!=="exec")return;if(S.exFocus)exFocus(false);exRtSet("drw",true);const b=document.querySelector('#main [data-exrs="drw"]');if(b&&b.focus)try{b.focus({preventScroll:true})}catch(e){}};
exDrwHtml=function(){const L=exDrwRows(),AL=mdAlerts().filter(a=>a.sym===EX.sym);
  const H=DRW.hosts.ex,sel=H&&H.sel,hide=DRW.hide;let h="";
  if(!L.length)h+='<p class="m exdlc">No drawings on '+esc(mkName(EX.sym))+'. Draw with the tools on the left of the chart.</p>';
  else h+='<p class="m exdlc">'+L.length+' drawing'+(L.length>1?"s":"")+' on '+esc(mkName(EX.sym))+(hide?' \u00b7 hidden on the chart':"")+'</p>'+
    (hide?'<button type="button" class="exlr" role="switch" aria-checked="false" data-exlay="drw"><span>Drawings<small>Show them on the chart</small></span><i class="sw" aria-hidden="true"></i></button>':"")+
    '<ul class="exdlu" aria-label="Drawings on '+esc(mkName(EX.sym))+'">'+L.map(d=>{const nm=DT[d.type][0],tx=String(d.text||"").trim(),on=!hide&&sel===d.id&&!d.hid,hd=!!d.hid,
      b='<i class="exdsw" style="background:'+esc(u4(d.color||DT_COL[d.type]||"#2962ff"))+'" aria-hidden="true"></i><span class="exdnm">'+esc(nm)+(tx?'<small>'+esc(tx)+'</small>':"")+'</span>',
      ib=(k,a,t)=>'<button type="button" class="exdx" data-mdot="'+k+':'+esc(d.id)+'" aria-label="'+esc(t+" "+nm+(tx?" "+tx:""))+'" aria-pressed="'+a+'" title="'+esc(t)+'">'+mdIco(k==="hid"?(hd?"eyeoff":"eye"):(d.lock?"lock":"unlock"))+'</button>';
      return'<li class="exdr'+(on?" on":"")+(hd?" mdhid":"")+'"'+(hd?' style="opacity:.55"':"")+'>'+(hide||hd?'<span class="exds">'+b+'</span>':'<button type="button" class="exds" data-exdsel="'+esc(d.id)+'" aria-pressed="'+on+'" title="Show on the chart and select">'+b+'</button>')+
        (hide?"":ib("hid",hd,hd?"Show":"Hide")+ib("lock",!!d.lock,d.lock?"Unlock":"Lock")+'<button type="button" class="exdx" data-exddel="'+esc(d.id)+'" aria-label="Delete '+esc(nm+(tx?" "+tx:""))+'" title="Delete (\u2318Z undoes)">'+drwIconB("trash")+'</button>')+'</li>'}).join("")+'</ul>';
  if(AL.length)h+='<p class="m exdlc mdalh">Alerts \u00b7 '+AL.length+'</p><ul class="exdlu mdalu" aria-label="Alerts on '+esc(mkName(EX.sym))+'">'+AL.map(a=>'<li class="exdr"><button type="button" class="exds" data-mdot="aed:'+esc(a.id)+'" title="Edit alert"><span class="mdic" aria-hidden="true">'+mdIco("bell")+'</span><span class="exdnm">'+esc(exPxFmt(a.price))+(a.label?'<small>'+esc(a.label)+'</small>':"")+'</span></button><button type="button" class="exdx" data-mdot="adl:'+esc(a.id)+'" aria-label="Remove alert at '+esc(exPxFmt(a.price))+'" title="Remove alert (\u2318Z undoes)">'+drwIconB("trash")+'</button></li>').join("")+'</ul>';
  return h};
main.addEventListener("click",e=>{const b=e.target.closest&&e.target.closest("[data-mdot]");if(!b)return;const [k,id]=b.dataset.mdot.split(":"),H=DRW.hosts.ex;e.stopPropagation();
  if(k==="hid"&&H){const o=dkFind(id);if(o)drwPatch(H,id,x=>{if(x.hid)delete x.hid;else x.hid=true},o.hid?"Drawing shown":"Drawing hidden");exDrwLive(true)}
  else if(k==="lock"&&H){const o=dkFind(id);if(o)drwPatch(H,id,x=>{if(x.lock)delete x.lock;else x.lock=true},o.lock?"Drawing unlocked":"Drawing locked");exDrwLive(true)}
  else if(k==="adl"){mdAlertRemove(id)}
  else if(k==="aed"){const a=mdAlerts().find(x=>x.id===id);if(a)mdAlertDlg({id:a.id,price:a.price,label:a.label,did:a.did})}});
/* ---- chart templates: settings/chart "chartTpl" {name:{chs,ict,lay}}. chs holds ONLY the chart-appearance keys of CHS: the Layers tab's strength sliders (exOpRow: ict, zones, posFill). Everything else in CHS (drw =
   defaults for new drawings, drwTpl = drawing templates, alerts, chartTpl, anything added later) is not part of a template: load merges the listed keys into the current CHS and ignores any other key a saved template holds. ---- */
const MD_TPL_KEYS=["ict","zones","posFill"];
const mdTpl=()=>{const t=CHS&&typeof CHS==="object"?CHS.chartTpl:null;return t&&typeof t==="object"&&!Array.isArray(t)?t:{}};
function mdTplSave(name){name=String(name||"").trim().slice(0,40);if(!name)return false;const chs={};for(const k of MD_TPL_KEYS)if(CHS&&CHS[k]!==undefined)chs[k]=JSON.parse(JSON.stringify(CHS[k]));
  const all=Object.assign({},mdTpl());all[name]={chs,ict:JSON.parse(JSON.stringify(ICTO)),lay:JSON.parse(JSON.stringify(EXLAY))};if(!CHS||typeof CHS!=="object")CHS={};CHS.chartTpl=all;chsSave();toast("Template "+name+" saved");return true}
function mdTplLoad(name){const t=mdTpl()[name];if(!t)return false;if(!CHS||typeof CHS!=="object")CHS={};const src=t.chs&&typeof t.chs==="object"?t.chs:{};for(const k of MD_TPL_KEYS){if(src[k]!==undefined)CHS[k]=JSON.parse(JSON.stringify(src[k]));else delete CHS[k]}/* a slider the template left at the standard goes back to the standard */chsSave();
  ICTO=Object.assign({},ICT_DEF,t.ict||{});try{localStorage.setItem("sfpIct",JSON.stringify(ICTO))}catch(x){}ICTV=JSON.stringify(ICTO);
  Object.assign(EXLAY,EXL0,t.lay||{});exLaySave();EX.dk0="";DRW.ver++;mdAV++;try{exOverlay(true)}catch(x){}try{exIctSync()}catch(x){}render();toast("Template "+name+" loaded");return true}
function mdTplDel(name){const all=Object.assign({},mdTpl());if(!all[name])return;delete all[name];CHS.chartTpl=all;chsSave();toast("Template "+name+" deleted")}
function mdTplSaveDlg(){mdForm({title:"Save chart template",owner:"tpl",ok:"Save",fields:[{k:"name",label:"Name",value:"",max:40,auto:true}],submit:v=>{const n=String(v.name).trim();if(!n)return"Give the template a name.";mdTplSave(n);return""}})}
let mdTplOpen=false;
let mdTplHook=false;const mdTplClick=e=>{if(!mdTplOpen)return;const k=e.target.closest&&e.target.closest(".mdky");if(!k||k.textContent!=="\u00d7")return;const row=k.closest(".mdi"),nm=row&&row.querySelector(".mdlb")&&row.querySelector(".mdlb").textContent;if(!nm||!mdTpl()[nm])return;e.stopPropagation();e.preventDefault();mdMenu.close("act");mdTplDel(nm)};
function mdTplItems(){const T=mdTpl(),names=Object.keys(T);mdTplOpen=true;if(!mdTplHook){mdTplHook=true;mdLayer().addEventListener("click",mdTplClick,true)}const it=[{id:"save",label:"Save chart template\u2026",icon:"plus",act:()=>mdTplSaveDlg()}];
  if(names.length){it.push({sep:true});names.forEach(n=>it.push({id:"t:"+n,label:n,icon:"template",key:"\u00d7",act:()=>mdTplLoad(n)}))}return it}
/* ---- Remove N indicators (ICT + Zones overlays that are on); ⌘Z restores ---- */
function mdIndCount(){return(EXLAY.ict?1:0)+(EXLAY.zones?1:0)}
function mdRemoveInd(){const was={ict:!!EXLAY.ict,zones:!!EXLAY.zones},n=mdIndCount();if(!n)return;const set=v=>{if(was.ict)EXLAY.ict=v;if(was.zones)EXLAY.zones=v;exLaySave();EX.dk0="";try{exOverlay(true)}catch(e){}render()};
  set(false);mdUndoPush(()=>set(true));toast("Removed "+n+" indicator"+(n>1?"s":"")+" \u00b7 \u2318Z to restore")}
/* ---- settings: the Layers tab (layer switches, strength sliders, ICT settings) is the Chart tab's settings ---- */
MDX.chartSettings=function(){if(S.view!=="exec")return;if(S.exFocus)exFocus(false);exRtSet("lay",true)};
/* ---- the menu ---- */
function mdCopy(t){const fb=()=>{const a=document.createElement("textarea");a.value=t;a.setAttribute("readonly","");a.style.cssText="position:fixed;left:-9999px;top:0;opacity:0";document.body.appendChild(a);a.select();try{document.execCommand("copy")}catch(e){}a.remove()};
  try{if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(t).catch(fb);return}}catch(e){}fb()}
function mdOrderSides(price){const last=exLastPx(),up=last==null||price>=last;return{sell:up?"limit":"stop",buy:up?"stop":"limit"}}
MDX.chartMenu=function(e,at){/* exAt (CI1) measures from the drawing layer, as the crosshair and a click placement do */let price=at&&at.price!=null?at.price:exLastPx();if(price==null||!EX.bars.length)return;price=dkRd(EX.sym,price);
  const P=exPxFmt(price),nm=mdCurName(),sd=mdOrderSides(price),g=id=>mdKeys.glyph(id),n=mdIndCount(),cur={x:at&&at.x,price,time:at&&at.time};
  const items=[{id:"reset",label:"Reset chart view",icon:"reset",key:"\u2325 R",act:()=>exPs("reset")},{sep:true},
    {id:"copy",label:"Copy price "+P,act:()=>{mdCopy(P);toast("Copied "+P)}},
    {id:"paste",label:"Paste",key:"\u2318 V",disabled:!(MDX.clip&&MDX.paste),act:()=>MDX.paste(at)},{sep:true},
    {id:"alert",label:"Add alert on "+nm+" at "+P+"\u2026",icon:"bell",key:g("md.alert"),act:()=>mdAlertDlg({price})},
    {id:"sell",label:"Sell 1 "+nm+" @ "+P+" "+sd.sell,icon:"sell",key:g("md.sell"),act:()=>mdPlace(-1,{entry:price},cur)},
    {id:"buy",label:"Buy 1 "+nm+" @ "+P+" "+sd.buy,icon:"buy",key:g("md.buy"),act:()=>mdPlace(1,{entry:price},cur)},
    {id:"order",label:"Add order on "+nm+" at "+P+"\u2026",icon:"order",key:g("md.order"),act:()=>mdOrderDlg(price,cur)},{sep:true},
    mdVLc[EX.sym]!=null?{id:"vlock",label:"Unlock vertical cursor line",checked:true,act:()=>mdVLockToggle(cur)}:{id:"vlock",label:"Lock vertical cursor line by time",icon:"lock",act:()=>mdVLockToggle(cur)},{sep:true},
    {id:"table",label:"Table view",icon:"table",act:()=>MDX.tableView()},{id:"tree",label:"Object tree",icon:"tree",act:()=>MDX.objectTree()},
    {id:"tpl",label:"Chart template",icon:"template",sub:()=>mdTplItems()}];
  if(n)items.push({sep:true},{id:"rmind",label:"Remove "+n+" indicator"+(n>1?"s":""),icon:"trash",act:()=>mdRemoveInd()});
  items.push({sep:true},{id:"settings",label:"Settings\u2026",icon:"gear",act:()=>MDX.chartSettings()});
  mdMenu.open({x:e.clientX,y:e.clientY,items,owner:"chartMenu",onClose:()=>{mdTplOpen=false}})};
/* ---- keys: Option+A alert, Option+Shift+S sell, Option+Shift+B buy, Shift+T add order (cursor price when the pointer is over the plot, else the last close) ---- */
const mdWhen=()=>mdIdle()&&!mdMenu.isOpen();
mdKeys.add("md.reset",{code:"KeyR",alt:true,label:"Reset chart view",run:()=>{}});/* the page owns the key; this only supplies the glyph */
mdKeys.add("md.alert",{code:"KeyA",alt:true,label:"Add alert",when:mdWhen,run:()=>{const c=mdCur();if(c)mdAlertDlg({price:c.price})}});
mdKeys.add("md.sell",{code:"KeyS",alt:true,shift:true,label:"Sell",when:mdWhen,run:()=>{const c=mdCur();if(c)mdPlace(-1,{entry:c.price},c)}});
mdKeys.add("md.buy",{code:"KeyB",alt:true,shift:true,label:"Buy",when:mdWhen,run:()=>{const c=mdCur();if(c)mdPlace(1,{entry:c.price},c)}});
mdKeys.add("md.order",{code:"KeyT",shift:true,label:"Add order",when:mdWhen,run:()=>{const c=mdCur();if(c)mdOrderDlg(c.price,c)}});
MDX.ci2={cpt:v=>{mdCpt=v},render:()=>drwRender(DRW.hosts.ex,true),soft:()=>drwRender(DRW.hosts.ex),vlock:()=>JSON.parse(JSON.stringify(mdVLc)),get CHS(){return CHS},get ICTO(){return ICTO},EXLAY,dkRd,mdAlerts};/* a handle for the tests (the page keeps its state block-scoped): the pointer point a crosshair move would have stored, the locked lines, the settings objects */

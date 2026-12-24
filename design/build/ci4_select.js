/* MARKET DESK CI4 (T-58): drawing selection on the Chart tab. A selected drawing gets: 8 handles (rectangle), a band on each axis with its dates and prices, a floating toolbar,
   a right-click menu, clone / copy / paste, a settings dialog. Nothing here runs until a drawing is selected: the only code on the render path is one test of H.sel / H.mdAx,
   the toolbar's keyboard / pointer guards exist only while something is selected, and pointer work stays in the engine's own rAF-coalesced drwMove. */
Object.assign(mdIcons,{pencil:"M10.5 3.5l2 2-7 7-3 1 1-3z",bucket:"M3 8.5L8 3.5l5 5-4.2 4.2a1.5 1.5 0 0 1-2.1 0zM13.5 11.5c.8 1 1 1.6 1 2a1 1 0 0 1-2 0c0-.4.2-1 1-2z",txt:"M3.5 3.5h9M8 3.5v9M6 12.5h4",
  more:"M3.2 8a1 1 0 1 0 2 0 1 1 0 1 0-2 0M7 8a1 1 0 1 0 2 0 1 1 0 1 0-2 0M10.8 8a1 1 0 1 0 2 0 1 1 0 1 0-2 0",alertplus:"M8 14a5.5 5.5 0 1 1 5.5-5.5M8 5v3.5l2 1.2M12.5 11v3M11 12.5h3",tplplus:"M2.5 2.5h4v4h-4zM9.5 2.5h4v4h-4zM2.5 9.5h4v4h-4zM11.5 9.5v4M9.5 11.5h4"});
const MD39_TF=[["m1","1m"],["m5","5m"],["m15","15m"],["h1","1H"],["h4","4H"],["d1","D"],["w1","W"],["mo1","M"]];
const MD39_FILL=t=>DRW_FO0[t]!=null;
/* the fill colour: the optional stored field fc (absent = the line colour, exactly as before CI4) */
const md39Fc=(d,c)=>d.fc?u4(d.fc):c;
const md39FcSw=(o,attr,cur)=>'<span class="mdsw">'+DT_PAL.map(c=>'<button type="button" '+attr+'="'+c+'" aria-label="Fill colour '+c+'" aria-pressed="'+(cur===c)+'" style="background:'+u4(c)+'"></button>').join("")+'<button type="button" '+attr+'="" aria-label="Fill the same colour as the line" title="Same colour as the line" aria-pressed="'+(!cur)+'" style="background:var(--plot)">=</button></span>';
const md39Name=o=>o&&!o.type?(o.dir>0?"long position":"short position"):(DT[o&&o.type]?DT[o.type][0]:"drawing").toLowerCase();
const md39Sel=()=>{const H=DRW.hosts.ex;return H&&H.sel&&S.view==="exec"?dkFind(H.sel):null};
/* ---------- rectangle handles: 4 corners (circles) + 4 edge midpoints (rounded squares), 12 px grab areas, 12 px edge bands ---------- */
const md39Hh='style="fill:var(--plot);stroke:var(--acc);stroke-width:1.6;pointer-events:none"';
function mdHit(d,k,x,y,cur,r){return'<circle class="pt" data-did="'+d.id+'" data-k="'+k+'" cx="'+x+'" cy="'+y+'" r="'+(r||12)+'" fill="transparent" stroke="none"'+(cur?' style="cursor:'+cur+'"':"")+'/>'}
/* the handles are drawn after every other drawing (drwRender appends H.mdHd), so a selected rectangle is never covered by the drawings over it; a small rectangle gets smaller grab circles (down to 7 px, 14 px wide) so that neighbours do not overlap */
function mdRectHd(H,d,on,x1,y1,x2,y2,c){if(!on)return"";const mn=Math.min(Math.abs(x2-x1),Math.abs(y2-y1)),rr=mn<48?Math.max(7,mn/4):12,ew=mn<48?Math.max(6,Math.round(mn/3)):12;const id=' data-did="'+d.id+'"',l=Math.min(x1,x2),t=Math.min(y1,y2),mx=(x1+x2)/2,my=(y1+y2)/2;let s="";
  const E=(k,a,b,c2,e,cur)=>'<line class="hit"'+id+' data-k="'+k+'" x1="'+a+'" y1="'+b+'" x2="'+c2+'" y2="'+e+'" stroke="transparent" stroke-width="'+ew+'" style="cursor:'+cur+'"/>';
  s+=E("et1",x1,y1,x1,y2,"ew-resize")+E("et2",x2,y1,x2,y2,"ew-resize")+E("ep1",x1,y1,x2,y1,"ns-resize")+E("ep2",x1,y2,x2,y2,"ns-resize");
  for(const [k,x,y] of [["a",x1,y1],["b",x2,y2],["c",x1,y2],["d",x2,y1]])s+=mdHit(d,k,x,y,(x===l)===(y===t)?"nwse-resize":"nesw-resize",rr)+'<circle class="mdh" cx="'+x+'" cy="'+y+'" r="5" '+md39Hh+'/>';
  for(const [k,x,y,cur] of [["et1",x1,my,"ew-resize"],["et2",x2,my,"ew-resize"],["ep1",mx,y1,"ns-resize"],["ep2",mx,y2,"ns-resize"]])s+=mdHit(d,k,x,y,cur,rr)+'<rect class="mdh" x="'+(x-4.5)+'" y="'+(y-4.5)+'" width="9" height="9" rx="2.5" '+md39Hh+'/>';
  H.mdHd=(H.mdHd||"")+s;return""}
/* ---------- the time / price range of a drawing, its box on screen, and whether it is drawn at all ---------- */
function md39Range(o){const t=[],p=[];
  switch(o.type){case"hline":p.push(o.p);break;case"vline":t.push(o.t1);break;case"hray":case"text":t.push(o.t1);p.push(o.p1);break;
    case"channel":t.push(o.t1,o.t2);p.push(o.p1,o.p2,o.p1+(o.off||0),o.p2+(o.off||0));break;default:t.push(o.t1,o.t2);p.push(o.p1,o.p2)}
  const f=a=>{a=a.filter(v=>v!=null&&isFinite(v));return a.length?[Math.min(...a),Math.max(...a)]:null};return{t:f(t),p:f(p)}}
function md39Box(G,o){const r=md39Range(o);let l=0,rr=G.W,t=0,b=G.H;
  if(r.t){const a=G.X(r.t[0]),c=G.X(r.t[1]);if(a==null||c==null)return null;l=a;rr=c}
  if(r.p){const a=G.Y(r.p[1]),c=G.Y(r.p[0]);if(a==null||c==null)return null;t=a;b=c}return{l,r:rr,t,b,rg:r}}
function md39Shown(o){if(!o||o.hid||DRW.hide)return false;if(Array.isArray(o.tfs)&&o.tfs.length&&o.tfs.indexOf(EX.tf)<0)return false;return true}
/* ---------- axis highlights: DOM over the two LWC axes, inline styles only, made on the first selection ---------- */
/* everything sits at left 0 / top 0 and is moved (and, for the bands, stretched) by transform alone, so a drag never writes a layout property */
const md39Lbl="position:absolute;left:0;top:0;display:none;z-index:6;pointer-events:none;box-sizing:border-box;height:18px;line-height:18px;padding:0 5px;border-radius:3px;font-size:11.5px;white-space:nowrap;background:var(--accf);color:var(--onacc);font-variant-numeric:tabular-nums";
const md39Bnd="position:absolute;left:0;top:0;transform-origin:0 0;display:none;z-index:5;pointer-events:none;background:color-mix(in srgb,var(--acc) 30%,transparent)";
function md39AxEls(H){if(H.mdAxE)return H.mdAxE;const p=H.svg.parentNode,mk=(n,css)=>{const e=document.createElement("div");e.className=n;e.style.cssText=css;e.setAttribute("aria-hidden","true");p.appendChild(e);return e};
  return H.mdAxE={tb:mk("mdax mdaxt",md39Bnd+";width:1px;height:28px"),pb:mk("mdax mdaxp",md39Bnd+";width:60px;height:1px"),t1:mk("mdax",md39Lbl),t2:mk("mdax",md39Lbl),p1:mk("mdax",md39Lbl+";width:60px"),p2:mk("mdax",md39Lbl+";width:60px")}}
/* a style or text write only when the value differs from the last one written (a drag redraws the axis highlight every frame; assigning the same style again still invalidates layout) */
function md39Sp(e,k,v){const c=e.__s||(e.__s={});if(c[k]!==v){c[k]=v;e.style[k]=v}}
/* the text node is kept and its value changed: replacing it would insert a node, which invalidates the page's :has() rules on every drag frame */
function md39Tx(e,v){if(e.__t!==v){e.__t=v;const n=e.firstChild;if(n)n.nodeValue=v;else e.textContent=v}}
function md39AxHide(H){H.mdAx=false;const E=H.mdAxE;if(E)for(const k in E)md39Sp(E[k],"display","none")}
function md39Date(t,intra){const d=new Date(t*1000),p=n=>String(n).padStart(2,"0");return WD[d.getUTCDay()]+" "+p(d.getUTCDate())+" "+MON[d.getUTCMonth()]+" '"+p(d.getUTCFullYear()%100)+(intra?" "+p(d.getUTCHours())+":"+p(d.getUTCMinutes()):"")}
function mdAx(H,G){if(H.id!=="ex")return;const o=G&&H.sel&&DK.drw[H.sel];
  if(!o||!md39Shown(o)||(EX.rp&&G.b.length&&(md39Range(o).t||[0])[0]>G.b[G.b.length-1].time)||(EX.box&&EX.box.closest&&EX.box.closest(".exw2.focus"))){md39AxHide(H);if(H.mdSel&&H.bar&&o)H.bar.hidden=true;return}
  if(H.mdSel&&H.bar&&H.bar.hidden)H.bar.hidden=false;const E=md39AxEls(H),B=md39Box(G,o);if(!B){md39AxHide(H);return}H.mdAx=true;const R=B.rg,W=G.W,Hh=G.H,intra=G.s<86400,AW=60;
  const tb=E.tb,pb=E.pb,show=(e,v)=>md39Sp(e,"display",v?"block":"none");
  if(R.t&&!(B.r<0||B.l>W)){const a=Math.max(0,B.l),b=Math.min(W,B.r);md39Sp(tb,"transform","translate("+a+"px,"+Hh+"px) scaleX("+Math.max(2,b-a)+")");show(tb,true);
    const lab=(e,t,x)=>{if(x<-1||x>W+1){show(e,false);return}const tx=md39Date(t,intra);md39Tx(e,tx);const hw=(tx.length*6.9+12)/2;md39Sp(e,"transform","translate("+Math.max(hw,Math.min(W+AW-hw,x))+"px,"+(Hh+4)+"px) translateX(-50%)");show(e,true)};
    lab(E.t1,R.t[0],G.X(R.t[0]));if(R.t[1]!==R.t[0])lab(E.t2,R.t[1],G.X(R.t[1]));else show(E.t2,false)}else{show(tb,false);show(E.t1,false);show(E.t2,false)}
  if(R.p&&!(B.b<0||B.t>Hh)){const a=Math.max(0,B.t),b=Math.min(Hh,B.b);md39Sp(pb,"transform","translate("+W+"px,"+a+"px) scaleY("+Math.max(2,b-a)+")");show(pb,true);
    const lab=(e,p,y)=>{if(y<-1||y>Hh+1){show(e,false);return}md39Tx(e,exPxFmt(p));md39Sp(e,"transform","translate("+W+"px,"+Math.max(0,Math.min(Hh-18,y-9))+"px)");show(e,true)};
    lab(E.p1,R.p[1],G.Y(R.p[1]));if(R.p[1]!==R.p[0])lab(E.p2,R.p[0],G.Y(R.p[0]));else show(E.p2,false)}else{show(pb,false);show(E.p1,false);show(E.p2,false)}}
/* ---------- the floating toolbar (it is the engine's own selection bar element, switched to the .mdftb look for non-position drawings on the Chart tab) ---------- */
const md39Sw=(lw,ls)=>'<svg viewBox="0 0 22 16" width="22" height="16" fill="none" stroke="currentColor" stroke-width="'+lw+'"'+(ls===1?' stroke-dasharray="5 3"':ls===2?' stroke-dasharray="1.2 3.2" stroke-linecap="round"':"")+' aria-hidden="true"><path d="M2 8h18"/></svg>';
function md39Pal(o,k){const cur=(o.color||DT_COL[o.type]||DT_COL.rect).toLowerCase(),lp=Math.round(drwLo(o)*100),fp=Math.round(drwFo(o)*100),t=o.type;
  const row=(kk,lab,v,min)=>'<label class="drwor"><b>'+lab+'</b><input type="range" min="'+min+'" max="100" step="1" value="'+v+'" data-dbr="'+kk+'" aria-label="'+lab+' opacity"><i data-dbv="'+kk+'">'+v+'%</i></label>';
  return'<div class="mdpal" role="dialog" aria-label="'+(k==="line"?"Line colour":"Fill colour")+'">'+(k==="fill"?md39FcSw(o,"data-ci4fc",(o.fc||"").toLowerCase()):'<span class="mdsw">'+DT_PAL.map(c=>'<button type="button" data-dbc="'+c+'" aria-label="'+(c===DT_PAL[DT_PAL.length-1]?"Ink (shown light on dark charts)":"Colour "+c)+'" aria-pressed="'+(cur===c)+'" style="background:'+u4(c)+'"></button>').join("")+'</span>')+
    (k==="line"?drwOpHtml(o):row("fo",t==="text"?"Box":"Fill",fp,0))+'</div>'}
function md39BarHtml(H,o){const pos=H.mdPop,col=u4(o.color||DT_COL[o.type]||DT_COL.rect),lk=!!o.lock,fill=MD39_FILL(o.type),txt=o.txt!=null?o.txt:(o.text||"");
  const B=(a,ic,tt,extra)=>'<button type="button" class="mdtb" data-mdt="'+a+'" title="'+tt+'" aria-label="'+tt+'"'+(extra&&extra.pressed!=null?' aria-pressed="'+extra.pressed+'"':"")+(extra&&extra.exp!=null?' aria-expanded="'+extra.exp+'"':"")+'>'+ic+((extra&&extra.sw)?'<i style="background:'+extra.sw+'"></i>':"")+((extra&&extra.lab)||"")+'</button>';
  const W=(a,btn,pop)=>'<span class="mdw">'+btn+(H.mdPop===a?pop:"")+'</span>';
  let h=mdFtb.grip+B("tpl",mdIco("template"),"Template")+
    W("line",B("line",mdIco("pencil"),"Line colour",{sw:col,exp:pos==="line",on:pos==="line"}),md39Pal(o,"line"))+
    (fill?W("fill",B("fill",mdIco("bucket"),"Fill colour and opacity",{sw:md39Fc(o,col),exp:pos==="fill",on:pos==="fill"}),md39Pal(o,"fill")):"")+
    (o.type==="fib"?'<button type="button" class="btn sm'+(o.f705?" on":"")+'" data-dbf="f705" title="Add the 0.705 level">0.705</button><button type="button" class="btn sm'+(o.fext?" on":"")+'" data-dbf="fext" title="Add extensions −0.27, −0.62, −1">Extensions</button>':"")+
    B("txt",mdIco("txt"),"Text",{on:H.mdTx||o.type==="text",pressed:!!(H.mdTx||o.type==="text")})+
    ((H.mdTx||o.type==="text")?'<input data-mdtx'+(o.type==="text"?" data-dbt":"")+' value="'+esc(txt)+'" placeholder="'+(o.type==="text"?"Text":"Label")+'" aria-label="'+(o.type==="text"?"Text":"Label")+'" maxlength="120">':"")+
    '<span class="mdsp"></span>'+B("lw",md39Sw(o.lw||1,0),"Line width",{lab:'<span>'+(o.lw||1)+'px</span>'})+B("ls",md39Sw(2,o.ls||0),"Line style")+'<span class="mdsp"></span>'+
    B("set",mdIco("gear"),"Settings")+(MDX.addAlert&&md39Alerts(o).length?B("alert",mdIco("alertplus"),"Add alert on this drawing"):"")+
    (o.type==="rect"?wzBarHtml(H,o):"")+
    B("lock",mdIco(lk?"lock":"unlock"),lk?"Unlock":"Lock: can’t be moved by accident",{on:lk,pressed:lk})+B("del",mdIco("trash"),"Delete (Del)")+B("more",mdIco("more"),"More");
  return h}
function mdBarOn(H,el,o){el.classList.add("mdftb");el.setAttribute("role","toolbar");el.setAttribute("aria-label","Drawing toolbar");el.style.right="auto";
  const fresh=H.mdSel!==o.id;if(fresh){H.mdSel=o.id;H.mdPos=null;H.mdPop="";H.mdTx=false;H.opOpen=false;H.wzOpen=false}if(!H.mdInit){H.mdInit=1;md39BarWire(H,el)}md39Guard(H,true);
  el.innerHTML=md39BarHtml(H,o);const gr=el.querySelector(".mdgrip");if(gr)mdFtb.drag(gr,el,{bounds:H.svg.parentNode,onEnd:(x,y)=>{H.mdPos={x,y}}});
  if(fresh||!H.mdPos&&!el.style.left)md39Place(H,el,o);else if(H.mdPos){el.style.left=H.mdPos.x+"px";el.style.top=H.mdPos.y+"px"}
  if(H.mdTxFocus){H.mdTxFocus=false;const i=el.querySelector("[data-mdtx]");if(i){i.focus();i.select()}}}
function mdBarOff(H,el){if(el.classList.contains("mdftb")){el.classList.remove("mdftb");el.removeAttribute("role");el.removeAttribute("aria-label");el.style.left="";el.style.right="";el.style.top=""}
  if(H.mdSel||H.mdAx){H.mdSel=null;H.mdPop="";H.mdTx=false;md39Guard(H,false);md39AxHide(H)}}
function md39Place(H,el,o){const G=drwGeo(H),bx=H.svg.parentNode,BW=bx.clientWidth||H.w+60,BH=bx.clientHeight||H.h+28,w=el.offsetWidth||430,h=el.offsetHeight||36;let x=(BW-60-w)/2,y=10;
  const B=G&&md39Box(G,o);if(B){x=(B.l+B.r)/2-w/2;y=B.t-h-12;if(y<8)y=B.b+12}
  x=Math.max(8,Math.min(BW-60-w-8,x));y=Math.max(8,Math.min(BH-28-h-8,y));el.style.left=x+"px";el.style.top=y+"px"}
/* the guard exists only while a drawing is selected: Delete / Backspace with a menu or a popover open only close it; a click outside closes the popover */
function md39Guard(H,on){if(on===!!H.mdG)return;H.mdG=on;const m=on?"addEventListener":"removeEventListener";window[m]("keydown",md39Key,true);window[m]("pointerdown",md39Down,true)}
function md39Key(e){const H=DRW.hosts.ex;if(!H||!H.mdSel)return;const k=e.key;if(k!=="Delete"&&k!=="Backspace"&&k!=="Escape")return;const t=e.target;
  if(t&&(t.isContentEditable||/^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName||"")))return;
  if(k==="Escape"){if(H.mdPop&&!mdMenu.isOpen()){e.preventDefault();e.stopPropagation();e.stopImmediatePropagation();md39Pop(H,"")}return}
  if(mdMenu.isOpen()||H.mdPop){e.preventDefault();e.stopPropagation();e.stopImmediatePropagation();if(mdMenu.isOpen())mdMenu.close("key");if(H.mdPop)md39Pop(H,"")}}
function md39Down(e){const H=DRW.hosts.ex;if(!H||!H.mdPop)return;if(H.bar&&H.bar.contains(e.target))return;md39Pop(H,"")}
function md39Pop(H,k){H.mdPop=k;const o=H.sel&&dkFind(H.sel);if(o)drwBar(H)}
function md39BarWire(H,el){el.addEventListener("keydown",e=>{const t=e.target;if(!t||!t.matches||!t.matches("[data-mdtx]"))return;e.stopPropagation();
    if(e.key==="Enter"){e.preventDefault();t.blur()}else if(e.key==="Escape"){e.preventDefault();t.value=t.defaultValue;H.mdTx=false;t.blur();const o=H.sel&&dkFind(H.sel);if(o)drwBar(H)}})}
/* what an alert on this drawing could sit at: [label, price] */
function md39Alerts(o){if(!o)return[];const f=v=>v!=null&&isFinite(v);let L=[];
  if(!o.type)L=[["Entry",o.entry],["Stop",o.sl],["Target",o.tp]];else switch(o.type){case"hline":L=[["Price",o.p]];break;case"hray":case"text":L=[["Price",o.p1]];break;case"vline":break;
    case"rect":case"prange":L=[["Top",Math.max(o.p1,o.p2)],["Bottom",Math.min(o.p1,o.p2)]];break;
    case"channel":L=[["Line 1 end",o.p2],["Line 1 start",o.p1],["Line 2 end",o.p2+(o.off||0)],["Line 2 start",o.p1+(o.off||0)]];break;
    case"drange":L=[["Start",o.p1],["End",o.p2]];break;default:L=[["Start",o.p1],["End",o.p2]]}return L.filter(x=>f(x[1]))}
function md39Alert(H,o){if(!MDX.addAlert||!o)return;const L=md39Alerts(o),nm=md39Name(o);if(!L.length){toast("A vertical line has no price to alert on");return}
  const go=(p,l)=>{MDX.addAlert({sym:o.sym,price:dkRd(o.sym,p),label:nm.charAt(0).toUpperCase()+nm.slice(1)+(l&&L.length>1?" "+l.toLowerCase():""),did:o.id})};
  if(L.length===1){go(L[0][1],"");return}
  const b=document.createElement("div");b.className="ci4d";b.innerHTML='<p class="ci4p">Which price?</p>'+L.map((x,i)=>'<label class="ci4r"><input type="radio" name="ci4a" value="'+i+'"'+(i===0?" checked":"")+'><span>'+esc(x[0])+'</span><b>'+esc(exPxFmt(x[1]))+'</b></label>').join("")+'<div class="ci4f"><button type="button" class="btn sm" data-ci4="cancel">Cancel</button><button type="button" class="btn sm pri" data-ci4="ok">Add alert</button></div>';
  b.addEventListener("click",e=>{const t=e.target.closest("[data-ci4]");if(!t)return;if(t.dataset.ci4==="cancel"){mdDlg.close("x");return}const r=b.querySelector("input:checked"),x=L[r?+r.value:0];mdDlg.close("act");go(x[1],x[0])});
  mdDlg.open({title:"Add alert on "+nm,w:340,body:b,owner:"ci4"})}
/* ---------- templates (settings/chart drwTpl: {type:{name:{color,lo,fo,lw,ls}}}) ---------- */
const MD39_TK=["color","fc","lo","fo","lw","ls"];
function md39Tpls(t){const T=CHS&&typeof CHS.drwTpl==="object"&&CHS.drwTpl?CHS.drwTpl:{};return T[t]&&typeof T[t]==="object"?T[t]:{}}
function md39TplSave(H,o,name){name=String(name||"").trim().slice(0,40);if(!name)return false;if(!CHS||typeof CHS!=="object")CHS={};if(!CHS.drwTpl||typeof CHS.drwTpl!=="object")CHS.drwTpl={};const T=CHS.drwTpl[o.type]=CHS.drwTpl[o.type]||{},st={};
  for(const k of MD39_TK)if(o[k]!=null)st[k]=o[k];if(!st.color)st.color=o.color||DT_COL[o.type];T[name]=st;chsSave();drwPatch(H,o.id,x=>{x.tpl=name});toast('Template "'+name+'" saved');return true}
function md39TplApply(H,o,name){const st=md39Tpls(o.type)[name];if(!st)return;drwPatch(H,o.id,x=>{for(const k of MD39_TK){if(st[k]!=null)x[k]=st[k];else delete x[k]}x.tpl=name},'Template "'+name+'" applied')}
function md39TplDel(o,name){const T=md39Tpls(o.type);if(!T[name])return;delete T[name];chsSave();toast('Template "'+name+'" deleted')}
function md39TplAsk(H,o){const b=document.createElement("div");b.className="ci4d";b.innerHTML='<label class="ci4p" for="ci4tn">Name for this '+esc(md39Name(o))+' look</label><input id="ci4tn" class="ci4i" maxlength="40" autofocus placeholder="e.g. Supply zone"><p class="ci4e" role="alert" hidden></p><div class="ci4f"><button type="button" class="btn sm" data-ci4="cancel">Cancel</button><button type="button" class="btn sm pri" data-ci4="ok">Save</button></div>';
  const ok=()=>{const v=b.querySelector("input").value.trim();if(!v){const e=b.querySelector(".ci4e");e.hidden=false;e.textContent="Type a name first.";return}mdDlg.close("act");md39TplSave(H,o,v)};
  b.addEventListener("click",e=>{const t=e.target.closest("[data-ci4]");if(!t)return;if(t.dataset.ci4==="cancel")mdDlg.close("x");else ok()});b.addEventListener("keydown",e=>{if(e.key==="Enter"){e.preventDefault();ok()}});
  mdDlg.open({title:"Save drawing template",w:360,body:b,owner:"ci4"})}
function md39TplItems(H,o){const T=md39Tpls(o.type),names=Object.keys(T).sort((a,b)=>a.localeCompare(b));
  const it=[{label:"Save as…",icon:"tplplus",act:()=>md39TplAsk(H,o)},{label:"Default look",icon:"reset",act:()=>drwPatch(H,o.id,x=>{for(const k of MD39_TK)delete x[k];x.color=DT_COL[o.type];Object.assign(x,drwDefOp(o.type));delete x.tpl},"Default look")}];
  if(names.length){it.push({sep:true});for(const n of names)it.push({label:n,checked:o.tpl===n?true:undefined,act:()=>md39TplApply(H,o,n)});it.push({sep:true},{label:"Delete template",icon:"trash",sub:names.map(n=>({label:n,danger:true,act:()=>md39TplDel(o,n)}))})}return it}
/* ---------- visual order, intervals, hide, lock ---------- */
function md39Order(H,o,how){o=dkFind(o.id)||o;const sym=o.sym,L=Object.values(DK.drw).filter(d=>d.sym===sym&&DT[d.type]).map((d,i)=>({d,i})).sort((a,b)=>(+a.d.z||0)-(+b.d.z||0)||a.i-b.i).map(x=>x.d),i=L.indexOf(o);if(i<0)return;
  const j=how==="front"?L.length-1:how==="back"?0:how==="fwd"?Math.min(L.length-1,i+1):Math.max(0,i-1);if(j===i){toast(how==="front"||how==="fwd"?"Already in front":"Already at the back");return}
  L.splice(i,1);L.splice(j,0,o);const ch=[];L.forEach((d,k)=>{if(d.z!==k+1)ch.push(d)});md39Many(H,ch,d=>{d.z=L.indexOf(d)+1},{front:"Brought to front",fwd:"Brought forward",back:"Sent to back",bwd:"Sent backward"}[how])}
/* one undo step for several drawings */
function md39Many(H,list,fn,msg){if(!list.length)return;const batch=list.map(d=>({id:d.id,kind:"d",before:JSON.parse(JSON.stringify(d))}));for(const d of list){fn(d);dkPut(d)}DK.hist.push({batch});if(DK.hist.length>80)DK.hist.shift();drwBar(H);drwRender(H,true);if(msg)H.a.toast(msg,true)}
function md39Tfs(H,o,k){o=dkFind(o.id)||o;let a=Array.isArray(o.tfs)&&o.tfs.length?o.tfs.slice():MD39_TF.map(x=>x[0]);
  if(k==="all")a=[];else{const i=a.indexOf(k);if(i>=0)a.splice(i,1);else a.push(k);if(!a.length)a=[];a=MD39_TF.map(x=>x[0]).filter(x=>a.indexOf(x)>=0)}
  drwPatch(H,o.id,x=>{if(!a.length||a.length===MD39_TF.length)delete x.tfs;else x.tfs=a},k==="all"?"Shows on every interval":"Visibility on intervals changed");
  const n=dkFind(o.id);if(n&&!md39Shown(n))drwSel(H,null)}
function md39TfItems(H,o){const on=Array.isArray(o.tfs)&&o.tfs.length&&o.tfs.length<MD39_TF.length?o.tfs:null;
  return[{label:"All",checked:!on,act:()=>md39Tfs(H,o,"all")},{sep:true}].concat(MD39_TF.map(([k,l])=>({label:l,checked:!on||on.indexOf(k)>=0,act:()=>md39Tfs(H,o,k)})))}
function md39Lock(H,o){drwPatch(H,o.id,x=>{x.lock=!x.lock},o.lock?"Unlocked":"Locked")}
function md39Hide(H,o){drwPatch(H,o.id,x=>{x.hid=true},"Hidden")}
/* ---------- clone, copy, paste ---------- */
function md39Dup(src){const n=JSON.parse(JSON.stringify(src));n.id=drwId("d");delete n.lock;delete n.hid;delete n.made;return n}
function md39Top(sym){let z=0;for(const d of Object.values(DK.drw))if(d.sym===sym&&DT[d.type])z=Math.max(z,+d.z||0);return z+1}
/* a new copy goes on top, but only when the asset already has a visual order (otherwise object order is enough and no field is added) */
function md39ZNew(n){const z=md39Top(n.sym);if(z>1)n.z=z}
/* ⌘-drag: the copy is made when the drag passes 4 px, and takes over the engine's one undo step (undo removes the copy) */
function md39CloneOk(e,o,el){return!!(e.metaKey&&!dkIsPos(o)&&(el.dataset.k==="move"||(o.type==="hline"&&el.dataset.k==="p")))}
function mdCloneStart(H,g){const n=md39Dup(g.d);DK.hist.pop();md39ZNew(n);dkSnap(n.id);dkPut(n);g.d=n;g.c=JSON.parse(JSON.stringify(n));g.clone=false;H.sel=n.id;drwBar(H)}
function md39Shift(G,o,n){const r=(t)=>t==null?t:drwTL(G,drwL(G,t)+n);if(o.t1!=null)o.t1=r(o.t1);if(o.t2!=null)o.t2=r(o.t2);if(o.type==="hline"&&G.s)o.p=dkRd(o.sym,o.p+drwAtr(G)*.5)}
function md39CloneMenu(H,o){const G=drwGeo(H);if(!G||dkIsPos(o))return;const n=md39Dup(o);md39ZNew(n);md39Shift(G,n,3);dkSnap(n.id);dkPut(n);drwSel(H,n.id);H.a.toast("Cloned",true)}
MDX.clip=null;
MDX.copy=function(id){const o=dkFind(id);if(!o||dkIsPos(o))return false;MDX.clip={kind:"drawing",obj:JSON.parse(JSON.stringify(o))};toast("Copied "+md39Name(o)+" (⌘V pastes it on "+mkName(o.sym)+")");return true};
MDX.paste=function(at){const c=MDX.clip,H=DRW.hosts.ex;if(!c||c.kind!=="drawing"||!H)return null;const src=c.obj;if(src.sym!==EX.sym){toast("This drawing was copied on "+mkName(src.sym)+": open "+mkName(src.sym)+" to paste it");return null}
  const n=md39Dup(src);n.sym=EX.sym;delete n.z;md39ZNew(n);if(at&&at.time!=null){const ts=[n.t1,n.t2].filter(v=>v!=null);if(ts.length){const d=at.time-Math.min(...ts);if(n.t1!=null)n.t1+=d;if(n.t2!=null)n.t2+=d}}
  if(at&&at.price!=null&&n.type==="hline")n.p=dkRd(n.sym,at.price);dkSnap(n.id);dkPut(n);drwSel(H,n.id);H.a.toast("Pasted",true);return n.id};
/* ---------- the right-click menu ---------- */
function md39Items(H,o,at){const pos=dkIsPos(o),nm=md39Name(o),I=[];
  if(MDX.addAlert&&md39Alerts(o).length)I.push({label:"Add alert on "+nm+"…",icon:"alertplus",key:mdKeys.glyph("ci4.alert"),act:()=>md39Alert(H,o)},{sep:true});
  if(!pos)I.push({label:"Template",icon:"template",sub:()=>md39TplItems(H,o)},{label:"Visual order",icon:"layers",sub:[{label:"Bring to front",act:()=>md39Order(H,o,"front")},{label:"Bring forward",act:()=>md39Order(H,o,"fwd")},{label:"Send backward",act:()=>md39Order(H,o,"bwd")},{label:"Send to back",act:()=>md39Order(H,o,"back")}]},
    {label:"Visibility on intervals",icon:"clock",sub:()=>md39TfItems(H,dkFind(o.id)||o)});
  if(MDX.objectTree)I.push({label:"Object tree",icon:"tree",act:()=>MDX.objectTree()});
  if(!pos)I.push({sep:true},{label:"Clone",icon:"clone",key:"\u2318 Drag",act:()=>md39CloneMenu(H,o)},{label:"Copy",icon:"copy",key:"\u2318 C",act:()=>MDX.copy(o.id)});
  I.push({sep:true},{label:o.lock?"Unlock":"Lock",icon:o.lock?"unlock":"lock",act:()=>md39Lock(H,o)});
  if(!pos)I.push({label:"Hide",icon:"eyeoff",act:()=>md39Hide(H,o)});
  I.push({label:"Remove",icon:"trash",key:"\u232b",act:()=>{H.sel=o.id;drwDelete(H)}});
  if(!pos)I.push({sep:true},{label:"Settings…",icon:"gear",act:()=>MDX.drawingSettings(o.id)});
  return I}
MDX.drawingMenu=function(e,id,at){const H=DRW.hosts.ex,o=dkFind(id);if(!H||!o)return;if(H.sel!==id)drwSel(H,id);mdMenu.open({x:e.clientX,y:e.clientY,items:md39Items(H,o,at),owner:"ci4"})};
/* the ... menu on the toolbar */
function md39More(H,o,btn){const r=btn.getBoundingClientRect();const I=[{label:"Clone",icon:"clone",key:"\u2318 Drag",act:()=>md39CloneMenu(H,o)},{label:"Copy",icon:"copy",key:"\u2318 C",act:()=>MDX.copy(o.id)},{sep:true},
  {label:"Visual order",icon:"layers",sub:[{label:"Bring to front",act:()=>md39Order(H,o,"front")},{label:"Bring forward",act:()=>md39Order(H,o,"fwd")},{label:"Send backward",act:()=>md39Order(H,o,"bwd")},{label:"Send to back",act:()=>md39Order(H,o,"back")}]},
  {label:"Visibility on intervals",icon:"clock",sub:()=>md39TfItems(H,dkFind(o.id)||o)},{sep:true},{label:"Hide",icon:"eyeoff",act:()=>md39Hide(H,o)}];
  if(MDX.objectTree)I.push({label:"Object tree",icon:"tree",act:()=>MDX.objectTree()});mdMenu.open({x:r.right-4,y:r.bottom+6,items:I,owner:"ci4"})}
/* ---------- toolbar events (called first from drwBarEvt) ---------- */
function mdBarEvt(H,o,e,b){const t=e.target;
  if(t&&t.matches&&t.matches("[data-mdtx]")){if(e.type==="change"){const v=t.value,cur=o.txt!=null?o.txt:(o.text||"");if(v!==cur)drwPatch(H,o.id,x=>{x.txt=v},"Text changed");else{H.mdTx=false;drwBar(H)}}return true}
  if(e.type==="input"&&t&&t.matches&&t.matches("[data-dbr]")){const k=t.dataset.dbr,iv=H.bar.querySelectorAll('[data-dbv="'+k+'"]');iv.forEach(x=>x.textContent=t.value+"%");return false}
  if(e.type==="click"&&b&&b.dataset.ci4fc!=null&&b.hasAttribute("data-ci4fc")){e.stopPropagation();const v=b.dataset.ci4fc;if(v!==(o.fc||""))drwPatch(H,o.id,x=>{if(v)x.fc=v;else delete x.fc},v?"Fill colour":"Fill follows the line colour");else drwBar(H);return true}
  if(e.type!=="click"||!b||!b.dataset.mdt)return false;const a=b.dataset.mdt;e.stopPropagation();
  if(a!=="line"&&a!=="fill"&&H.mdPop)H.mdPop="";
  if(a==="line"||a==="fill"){H.mdPop=H.mdPop===a?"":a;H.wzOpen=false;drwBar(H);return true}
  if(a==="txt"){if(o.type!=="text"){H.mdTx=!H.mdTx;H.mdTxFocus=H.mdTx}drwBar(H);return true}
  if(a==="lock"){md39Lock(H,o);return true}if(a==="del"){drwDelete(H);return true}if(a==="set"){MDX.drawingSettings(o.id);return true}if(a==="alert"){md39Alert(H,o);return true}
  if(a==="tpl"){const r=b.getBoundingClientRect();mdMenu.open({x:r.left,y:r.bottom+6,items:md39TplItems(H,o),owner:"ci4"});return true}
  if(a==="lw"){const r=b.getBoundingClientRect();mdMenu.open({x:r.left,y:r.bottom+6,owner:"ci4",items:[1,2,3,4].map(n=>({label:n+"px",icon:md39Sw(n,0),checked:(o.lw||1)===n?true:undefined,act:()=>drwPatch(H,o.id,x=>{x.lw=n},"Line width "+n+" px")}))});return true}
  if(a==="ls"){const r=b.getBoundingClientRect();mdMenu.open({x:r.left,y:r.bottom+6,owner:"ci4",items:[["Solid",0],["Dashed",1],["Dotted",2]].map(([l,v])=>({label:l,icon:md39Sw(2,v),checked:(o.ls||0)===v?true:undefined,act:()=>drwPatch(H,o.id,x=>{x.ls=v},l+" line")}))});return true}
  if(a==="more"){md39More(H,o,b);return true}return false}
/* ---------- settings dialog: Style, Coordinates, Visibility; Apply = one drwPatch ---------- */
const md39Pt=(o)=>{const T=o.type;if(T==="hline")return[["p","Price"]];if(T==="vline")return[["t1","Time"]];if(T==="hray"||T==="text")return[["p1","Price"],["t1","Time"]];
  const L=[["p1","Price 1"],["t1","Time 1"],["p2","Price 2"],["t2","Time 2"]];if(T==="channel")L.push(["off","Channel width (price)"]);return L};
const md39TStr=t=>new Date(t*1000).toISOString().slice(0,16).replace("T"," ");
function md39ParseT(s){const m=/^\s*(\d{4})-(\d{2})-(\d{2})(?:[ T](\d{2}):(\d{2}))?\s*$/.exec(String(s));if(!m)return null;const v=Date.UTC(+m[1],+m[2]-1,+m[3],+(m[4]||0),+(m[5]||0))/1000;
  const d=new Date(v*1000);return isFinite(v)&&d.getUTCMonth()===+m[2]-1&&(+m[4]||0)<24&&(+m[5]||0)<60?v:null}
MDX.drawingSettings=function(id){const H=DRW.hosts.ex,o=dkFind(id);if(!H||!o||dkIsPos(o))return;mdMenu.close("dlg");const nm=md39Name(o),fill=MD39_FILL(o.type),col=(o.color||DT_COL[o.type]||DT_COL.rect).toLowerCase(),dec=dkDec(o.sym);
  const b=document.createElement("div");b.className="ci4d";
  const tf=Array.isArray(o.tfs)&&o.tfs.length?o.tfs:MD39_TF.map(x=>x[0]);
  b.innerHTML='<div class="ci4t" role="tablist">'+[["style","Style"],["coords","Coordinates"],["vis","Visibility"]].map(([k,l],i)=>'<button type="button" role="tab" class="ci4tb" data-ci4tab="'+k+'" aria-selected="'+(!i)+'">'+l+'</button>').join("")+'</div>'+
  '<div class="ci4s" data-s="style"><div class="ci4g"><span>Colour</span><span class="mdsw">'+DT_PAL.map(c=>'<button type="button" data-ci4c="'+c+'" aria-label="Colour '+c+'" aria-pressed="'+(col===c)+'" style="background:'+u4(c)+'"></button>').join("")+'</span></div>'+
    (fill?'<div class="ci4g"><span>'+(o.type==="text"?"Box colour":"Fill colour")+'</span>'+md39FcSw(o,"data-ci4fc",(o.fc||"").toLowerCase())+'</div>':"")+
    '<label class="ci4g"><span>Line opacity</span><input type="range" min="'+(o.type==="text"?30:10)+'" max="100" value="'+Math.round(drwLo(o)*100)+'" data-ci4f="lo"></label>'+
    (fill?'<label class="ci4g"><span>'+(o.type==="text"?"Box":"Fill")+' opacity</span><input type="range" min="0" max="100" value="'+Math.round(drwFo(o)*100)+'" data-ci4f="fo"></label>':"")+
    '<label class="ci4g"><span>Line width</span><select data-ci4f="lw"><option value="">Default</option>'+[1,2,3,4].map(n=>'<option value="'+n+'"'+(o.lw===n?" selected":"")+'>'+n+' px</option>').join("")+'</select></label>'+
    '<label class="ci4g"><span>Line style</span><select data-ci4f="ls"><option value="">Default</option>'+[["Solid",0],["Dashed",1],["Dotted",2]].map(([l,v])=>'<option value="'+v+'"'+(o.ls===v?" selected":"")+'>'+l+'</option>').join("")+'</select></label>'+
    '<label class="ci4g"><span>Text</span><input class="ci4i" data-ci4f="txt" maxlength="120" value="'+esc(o.txt!=null?o.txt:(o.text||""))+'"></label></div>'+
  '<div class="ci4s" data-s="coords" hidden>'+md39Pt(o).map(([k,l])=>'<label class="ci4g"><span>'+l+'</span><input class="ci4i" data-ci4p="'+k+'" value="'+esc(k[0]==="t"?md39TStr(o[k]):(o[k]==null?"":dkP(o.sym,o[k])))+'" inputmode="'+(k[0]==="t"?"text":"decimal")+'" '+(k[0]==="t"?'placeholder="YYYY-MM-DD HH:MM"':"")+'></label>').join("")+'<p class="ci4h">Times are New York (ET), like the chart. Prices use the symbol\u2019s decimals ('+dec+').</p></div>'+
  '<div class="ci4s" data-s="vis" hidden><label class="ci4c"><input type="checkbox" data-ci4v="all"'+(Array.isArray(o.tfs)&&o.tfs.length&&o.tfs.length<MD39_TF.length?"":" checked")+'><span>All intervals</span></label><div class="ci4vg">'+MD39_TF.map(([k,l])=>'<label class="ci4c"><input type="checkbox" data-ci4v="'+k+'"'+(tf.indexOf(k)>=0?" checked":"")+'><span>'+l+'</span></label>').join("")+'</div></div>'+
  '<p class="ci4e" role="alert" hidden></p><div class="ci4f"><button type="button" class="btn sm" data-ci4="cancel">Cancel</button><button type="button" class="btn sm pri" data-ci4="apply">Apply</button></div>';
  let pick=col,pickFc=(o.fc||"").toLowerCase();const err=m=>{const e=b.querySelector(".ci4e");e.hidden=!m;e.textContent=m||""};
  const apply=()=>{const v=k=>b.querySelector('[data-ci4f="'+k+'"]'),upd={};
    for(const [k,l] of md39Pt(o)){const el=b.querySelector('[data-ci4p="'+k+'"]'),s=el.value.trim();let n;
      if(k[0]==="t"){n=md39ParseT(s);if(n==null){err(l+": use YYYY-MM-DD HH:MM (New York time)");return}}else{n=s===""?NaN:+s;if(!isFinite(n)||(k!=="off"&&!(n>0))){err(l+": type a price"+(k==="off"?"":" above 0"));return}n=dkRd(o.sym,n)}upd[k]=n}
    const checks=[...b.querySelectorAll("[data-ci4v]")].filter(x=>x.dataset.ci4v!=="all"),sel=checks.filter(x=>x.checked).map(x=>x.dataset.ci4v),all=b.querySelector('[data-ci4v="all"]').checked;
    if(!all&&!sel.length){err("Visibility: pick at least one interval");return}
    const lo=+v("lo").value/100,fo=v("fo")?+v("fo").value/100:null,lw=v("lw").value,ls=v("ls").value,tx=v("txt").value;
    mdDlg.close("act");
    drwPatch(H,o.id,x=>{if(pick!==col)x.color=pick;if(fill&&pickFc!==(o.fc||"").toLowerCase()){if(pickFc)x.fc=pickFc;else delete x.fc}if(Math.abs(lo-drwLo(x))>.004)x.lo=+lo.toFixed(2);if(fo!=null&&Math.abs(fo-drwFo(x))>.004)x.fo=+fo.toFixed(2);
      if(lw==="")delete x.lw;else x.lw=+lw;if(ls==="")delete x.ls;else x.ls=+ls;if(tx!==(x.txt!=null?x.txt:(x.text||"")))x.txt=tx;Object.assign(x,upd);
      if(all||sel.length===MD39_TF.length)delete x.tfs;else x.tfs=MD39_TF.map(y=>y[0]).filter(y=>sel.indexOf(y)>=0)},"Settings applied");
    const n=dkFind(o.id);if(n&&!md39Shown(n))drwSel(H,null)};
  b.addEventListener("click",e=>{const t=e.target.closest("button,input");if(!t)return;
    if(t.dataset.ci4==="cancel"){mdDlg.close("x");return}if(t.dataset.ci4==="apply"){apply();return}
    if(t.dataset.ci4tab){b.querySelectorAll(".ci4tb").forEach(x=>x.setAttribute("aria-selected",x===t));b.querySelectorAll(".ci4s").forEach(x=>x.hidden=x.dataset.s!==t.dataset.ci4tab);return}
    if(t.hasAttribute("data-ci4fc")){pickFc=t.dataset.ci4fc;b.querySelectorAll("[data-ci4fc]").forEach(x=>x.setAttribute("aria-pressed",x===t))}
    if(t.dataset.ci4c){pick=t.dataset.ci4c;b.querySelectorAll("[data-ci4c]").forEach(x=>x.setAttribute("aria-pressed",x===t))}
    if(t.dataset.ci4v){const all=b.querySelector('[data-ci4v="all"]'),cs=[...b.querySelectorAll("[data-ci4v]")].filter(x=>x!==all);if(t===all){if(all.checked)cs.forEach(x=>x.checked=true)}else all.checked=cs.every(x=>x.checked)}});
  b.addEventListener("keydown",e=>{if(e.key==="Enter"&&e.target.matches("input:not([type=checkbox]):not([type=range])")){e.preventDefault();apply()}});
  mdDlg.open({title:nm.charAt(0).toUpperCase()+nm.slice(1)+" settings",w:430,body:b,owner:"ci4"})};
/* ---------- keys: ⌘C / ⌘V and ⌥A (needs a selected drawing; CI2's ⌥A on the chart needs none) ---------- */
mdKeys.add("ci4.copy",{code:"KeyC",meta:true,label:"Copy drawing",when:()=>{const o=md39Sel();return!!o&&!dkIsPos(o)&&!(window.getSelection&&String(window.getSelection()))},run:()=>{const H=DRW.hosts.ex;if(H&&H.sel)MDX.copy(H.sel)}});
mdKeys.add("ci4.paste",{code:"KeyV",meta:true,label:"Paste drawing",when:()=>!!MDX.clip&&MDX.clip.kind==="drawing",run:()=>{MDX.paste()}});
mdKeys.addFirst("ci4.alert",{code:"KeyA",alt:true,label:"Add alert on the selected drawing",when:()=>{const o=md39Sel();return!!o&&!!MDX.addAlert&&md39Alerts(o).length>0},run:()=>{const o=md39Sel();if(o)md39Alert(DRW.hosts.ex,o)}});

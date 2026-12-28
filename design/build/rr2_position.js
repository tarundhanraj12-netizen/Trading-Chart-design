/* MARKET DESK RR2 (TradingView's Long / Short Position tool): the helpers. Everything here reads the stored position; the optional fields
   te (end of the box, NY seconds), tfc and sfc (target / stop fill colours) are written only by a user action. Without them a position
   sits and looks as before. R, lots and results are dkOutcome / dkRiskUsd / dkLots, unchanged. */
const RR2_UP="#089981",RR2_DN="#f23645",RR2_N="#787b86";
const rr2Tc=t=>t.tfc?u4(t.tfc):RR2_UP,rr2Sc=t=>t.sfc?u4(t.sfc):RR2_DN;
/* the labels are rebuilt on every frame of a drag: the ink per colour and the money formatter are made once (same text as tgInk and dkUsd) */
const RR2_INK={},rr2Ink=bg=>RR2_INK[bg]||(RR2_INK[bg]=tgInk(bg)),RR2_NF=new Intl.NumberFormat("en-US",{maximumFractionDigits:0}),rr2Usd=v=>(v<0?"−$":"$")+RR2_NF.format(Math.abs(v));
/* the box's right edge: the dragged end if there is one, else the exit (at least 110 px), as before */
function rr2X2(G,t,o,x1){if(t.te!=null&&t.te>t.t){/* an older build or a rollback moves t and keeps te: a te not after t is ignored */const x=G.X(t.te);if(x!=null)return Math.max(x,x1+16)}const xe=o.t!=null?G.X(o.t):null;return Math.max(xe??x1,x1+110)}
/* distance in price, percent of the entry, and ticks (one tick = the last decimal the market is quoted in) */
const rr2Dist=(sym,d,entry)=>dkP(sym,d)+" ("+(entry?(d/entry*100).toFixed(2):"0.00")+"%) "+Math.round(d*Math.pow(10,dkDec(sym)));
function rr2Box(cx,cy,lines,bg){const w=Math.max(...lines.map(s=>s.length))*6.6+14,h=lines.length*16+6,y=cy-h/2,ink=rr2Ink(bg);
  return'<rect class="rr2l" x="'+(cx-w/2)+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="4" fill="'+bg+'"/>'+lines.map((s,i)=>'<text x="'+cx+'" y="'+(y+15+i*16)+'" text-anchor="middle" fill="'+ink+'">'+esc(s)+'</text>').join("")}
/* the three labels: target and stop outside the box, the centre box beside the entry line, in the taller zone (the handles stay clear). Money and quantity are left out when the account
   settings give no risk in $. The PnL is the risk in $ times dkOutcome's R (an open one: at the last close in the loaded candles). */
function rr2Labels(G,t,o,cx,ye,ys,yt){const sym=G.sym,up=t.dir>0,risk=Math.abs(t.entry-t.sl),rew=Math.abs(t.tp-t.entry),ru=dkRiskUsd(t),money=ru>0&&risk>0;
  const R=o.kind!=="bad"&&o.kind!=="nodata"?o.R:null;/* the same R as the outcome tag beside the box, so the two agree */
  const pnl=money&&R!=null?ru*R:null,l1=[];if(pnl!=null)l1.push((o.kind==="open"?"Open":"Closed")+" PnL: "+rr2Usd(pnl));const lots=dkLots(t);if(money&&lots>0)l1.push("Qty: "+lots.toFixed(2)+" lots");
  const mid=(l1.length?[l1.join(", ")]:[]).concat("Risk/reward ratio: "+(risk?rew/risk:0).toFixed(2));
  return rr2Box(cx,up?yt-16:yt+16,["Target: "+rr2Dist(sym,rew,t.entry)+(money?", Amount: "+rr2Usd(ru*rew/risk):"")],rr2Tc(t))+
    rr2Box(cx,up?ys+16:ys-16,["Stop: "+rr2Dist(sym,risk,t.entry)+(money?", Amount: "+rr2Usd(-ru):"")],rr2Sc(t))+
    rr2Box(cx,ye+(Math.abs(yt-ye)>=Math.abs(ys-ye)?(yt<ye?-29:29):(ys<ye?-29:29)),mid,pnl>0?RR2_UP:pnl<0?RR2_DN:RR2_N)}
/* a handle: the 12 px grab area (M28) under the 5 px dot */
function drwPosHd(H,t,k,x,y,c,cur){const st=' style="cursor:'+cur+'"';return'<circle class="pt" data-did="'+t.id+'" data-k="'+k+'" cx="'+x+'" cy="'+y+'" r="12" fill="transparent" stroke="none"'+st+'/>'+drwHd(H,t,k,x,y,c).replace('class="pt"','class="pt"'+st)}
function drwPosSvg(H,G,t){if(G.s>86400)return"";const sym=G.sym,o=dkOutcome(t),x1=G.X(t.t),ye=G.Y(t.entry),ys=G.Y(t.sl),yt=G.Y(t.tp);if([x1,ye,ys,yt].some(v=>v==null))return"";
  const pf=chsOp("posFill",.2,0),pfa=pf===.2?".2":opF(pf),pfs=pf===.2?".27":pfa,x2=rr2X2(G,t,o,x1),w=x2-x1,sel=H.sel===t.id,id=' data-did="'+t.id+'"',tc=rr2Tc(t),sc=rr2Sc(t);
  let s='<rect class="fill"'+id+' data-k="move" x="'+x1+'" y="'+Math.min(yt,ye)+'" width="'+w+'" height="'+Math.abs(ye-yt)+'" fill="'+tc+'" fill-opacity="'+pfa+'"/><rect class="fill"'+id+' data-k="move" x="'+x1+'" y="'+Math.min(ys,ye)+'" width="'+w+'" height="'+Math.abs(ye-ys)+'" fill="'+sc+'" fill-opacity="'+pfs+'"/>'+
    '<line x1="'+x1+'" x2="'+x2+'" y1="'+ye+'" y2="'+ye+'" stroke="'+(sel?H.ink:"#787b86")+'" stroke-width="1.2"/>';
  if(!t.lock)for(const [k,y] of [["tp",yt],["sl",ys],["entry",ye]])s+='<line class="ns"'+id+' data-k="'+k+'" x1="'+x1+'" x2="'+x2+'" y1="'+y+'" y2="'+y+'" stroke="transparent" stroke-width="16"/>';
  s+=drwTag(x2+(sel?14:6),ye,(o.kind==="open"?"Open ":"")+dkR(o.R),DK_KIND[o.kind][1]);
  if(sel){G.rr2={id:t.id,x2};s+=rr2Extras(H,G,t,o,x1,x2,ye,ys,yt)}/* the highlights and the toolbar's place read the same right edge */
  return s}
/* what a selected or hovered position shows on top of its box: the three labels and, unless locked, the four handles */
function rr2Extras(H,G,t,o,x1,x2,ye,ys,yt){return rr2Labels(G,t,o,(x1+x2)/2,ye,ys,yt)+(t.lock?"":drwPosHd(H,t,"tp",x1,yt,rr2Tc(t),"ns-resize")+drwPosHd(H,t,"sl",x1,ys,rr2Sc(t),"ns-resize")+drwPosHd(H,t,"en",x1,ye,H.ink,"move")+drwPosHd(H,t,"te",x2,ye,H.ink,"ew-resize"))}
/* a move in time: the entry candle follows the pointer by whole bars (M28's own rule); a dragged end moves with it */
function rr2Time(G,g,d,c,x){const l=G.Lx(x);if(l==null||g.l0==null)return;d.t=drwTL(G,Math.round(drwL(G,c.t)+l-g.l0));const k=drwBarAt(G,d.t);if(!k){const b=G.b;d.t=b[Math.max(0,Math.min(b.length-1,Math.round(drwL(G,d.t))))].time}d.week=dkWeekOf(d.t);
  if(c.te!=null)d.te=d.t===c.t?c.te:drwTL(G,Math.round(drwL(G,c.te)+drwL(G,d.t)-drwL(G,c.t)))}
/* the entry handle: the entry price alone (kept one tick inside the stop and the target) and the time */
function rr2Entry(H,G,g,d,c,x,y,p){const s=d.sym,tk=Math.pow(10,-G.dec),q=drwPt(H,G,x,y,false,10);/* a sideways move leaves the price alone; the magnet snaps only on a mostly vertical one */
  const dy=Math.abs(y-g.y0),v=dy<4?c.entry:DRW.mag&&dy>=Math.abs(x-g.x0)&&q&&q.p!==dkRd(s,p)?q.p:c.entry+(p-g.p0);
  const lo=Math.min(d.sl,d.tp)+tk,hi=Math.max(d.sl,d.tp)-tk;if(dy<4)d.entry=c.entry;else if(lo<=hi)d.entry=dkRd(s,Math.max(lo,Math.min(hi,v)));
  const l=G.Lx(x);if(l!=null&&g.l0!=null&&(d.t!==c.t||Math.round(l-g.l0)))rr2Time(G,g,d,c,x)}
/* the right-edge handle: the width in time, at least one bar; the outcome does not read it */
function rr2Width(G,g,d,c,x){if(g.x2==null)g.x2=rr2X2(G,c,dkOutcome(c),G.X(c.t));const l=G.Lx(x),e=G.Lx(g.x2);if(l==null||e==null||g.l0==null)return;d.te=drwTL(G,Math.max(Math.round(drwL(G,d.t))+1,Math.round(e+l-g.l0)))}
/* No hover while a button is held (a pan or a drag passing over a position). */
/* hover: the labels and handles of the position under the pointer, as one group added over the drawings: entering or leaving never redraws
   the chart's drawings. Only a position's own elements listen (pointerenter), so crossing other drawings costs nothing; the listener that
   ends the hover exists only while one is hovered */
/* the positions are the last things drawn (only a selected rectangle's handles may follow them), so the walk starts at the end and stops at the
   first drawing before them: a redraw during a pan or a drag never walks the other drawings */
function rr2Bind(H,root){let seen=false;for(let el=(root||H.svg).lastElementChild;el;el=el.previousElementSibling){const id=el.getAttribute("data-did");if(id===null)continue;if(DK.pos[id]){seen=true;el.onpointerenter=H.rr2In||(H.rr2In=e=>{if(!e.buttons)rr2Hover(H,e.currentTarget.getAttribute("data-did"))})}else if(seen)break}}
function rr2Over(H,G){if(H.rr2G){H.rr2G.remove();H.rr2G=null}const t=H.hov&&H.hov!==H.sel&&DK.pos[H.hov];if(!t||DRW.hide)return;if(!(H.rr2C&&H.rr2C[t.id])){G=G||drwGeo(H);if(!G||G.s>86400||!drwList(H,G.sym).includes(t))return}
  const C=H.rr2C||(H.rr2C={});let g=C[t.id];/* built once, shown again as it is until the next redraw */
  if(!g){const x1=G.X(t.t),ye=G.Y(t.entry),ys=G.Y(t.sl),yt=G.Y(t.tp);if([x1,ye,ys,yt].some(v=>v==null))return;const o=dkOutcome(t);g=C[t.id]=document.createElementNS("http://www.w3.org/2000/svg","g");
    g.setAttribute("class","rr2ov");g.innerHTML=rr2Extras(H,G,t,o,x1,rr2X2(G,t,o,x1),ye,ys,yt);rr2Bind(H,g)}H.svg.appendChild(H.rr2G=g)}
function rr2Hover(H,id){if(H.drag||H.draft||H.place||id===(H.hov||null))return;H.hov=id;
  if(id&&!H.rr2Out){H.rr2Out=e=>{const t=e.target;if(H.drag||H.draft||H.place||(t.dataset&&t.dataset.did===H.hov&&H.svg.contains(t)))return;rr2Hover(H,null)};addEventListener("pointerover",H.rr2Out,true)}
  if(!id&&H.rr2Out){removeEventListener("pointerover",H.rr2Out,true);H.rr2Out=null}rr2Over(H,null)}
/* ---------- the floating toolbar for a position: fill colours, exact prices and R (M28), lock, delete ---------- */
const rr2Sw=(o,f,def)=>'<span class="mdsw">'+DT_PAL.map(c=>'<button type="button" data-rr2c="'+f+":"+c+'" aria-label="'+(c===DT_PAL[DT_PAL.length-1]?"Ink (shown light on dark charts)":"Colour "+c)+'" aria-pressed="'+((o[f]||"")===c)+'" style="background:'+u4(c)+'"></button>').join("")+'</span><button type="button" class="drwol" data-rr2c="'+f+':" aria-pressed="'+!o[f]+'">Default colour</button>';
function rr2BarHtml(H,o){const lk=!!o.lock;
  const F=(a,f,def,tt)=>'<span class="mdw"><button type="button" class="mdtb" data-mdt="'+a+'" title="'+tt+'" aria-label="'+tt+'" aria-expanded="'+(H.mdPop===a)+'">'+mdIco("bucket")+'<i style="background:'+(o[f]?u4(o[f]):def)+'"></i></button>'+(H.mdPop===a?'<div class="mdpal" role="dialog" aria-label="'+tt+'">'+rr2Sw(o,f,def)+'</div>':"")+'</span>';
  return mdFtb.grip+'<b>'+(o.dir>0?"Long":"Short")+' position</b>'+F("tfill","tfc",RR2_UP,"Target fill colour")+F("sfill","sfc",RR2_DN,"Stop fill colour")+'<span class="mdsp"></span>'+drwRrHtml(o)+'<span class="mdsp"></span>'+
    '<button type="button" class="mdtb" data-dbl aria-pressed="'+lk+'" title="'+(lk?"Unlock":"Lock: can’t be moved by accident")+'" aria-label="'+(lk?"Unlock":"Lock")+'">'+mdIco(lk?"lock":"unlock")+'</button><button type="button" class="mdtb" data-dbd title="Delete (Del)" aria-label="Delete">'+mdIco("trash")+'</button>'}
/* the selected position's box on screen and its range (the axis highlights and the toolbar's place) */
function rr2Range(G,o){const x1=G.X(o.t),Y=[o.tp,o.entry,o.sl].map(p=>G.Y(p));if(x1==null||Y.some(v=>v==null))return null;const x2=G.rr2&&G.rr2.id===o.id?G.rr2.x2:rr2X2(G,o,dkOutcome(o),x1),l=G.Lx(x2);
  return{l:x1,r:x2,t:Math.min(...Y),b:Math.max(...Y),rg:{t:[o.t,o.te!=null&&o.te>o.t?o.te:(l==null?o.t:drwTL(G,Math.round(l)))],p:[Math.min(o.sl,o.tp),Math.max(o.sl,o.tp)]}}}
/* the start and end time labels of a narrow position are set side by side instead of on top of each other */
function rr2AxTimes(G,E,R){const a=E.t1,b=E.t2;if(!a||!b||a.style.display==="none"||b.style.display==="none")return;const x0=G.X(R.t[0]),x1=G.X(R.t[1]),hw=(Math.max(a.textContent.length,b.textContent.length)*6.9+12)/2;if(x0==null||x1==null||x1-x0>=2*hw+2)return;
  const m=Math.max(2*hw+1,Math.min(G.W+60-2*hw-1,(x0+x1)/2));md39Sp(a,"transform","translate("+(m-hw-1)+"px,"+(G.H+4)+"px) translateX(-50%)");md39Sp(b,"transform","translate("+(m+hw+1)+"px,"+(G.H+4)+"px) translateX(-50%)")}
/* price-axis labels for the target, the entry and the stop, in their colours; one that would sit on the chart's last-price label (the close of
   the last bar in view) is moved just above or below it */
function rr2AxPrices(H,G,o,E){const p=H.svg.parentNode,L=[[o.tp,rr2Tc(o)],[o.entry,RR2_N],[o.sl,rr2Sc(o)]],r=G.ts.getVisibleLogicalRange(),b=r&&G.b[Math.max(0,Math.min(G.b.length-1,Math.floor(r.to)))],yl=b?G.Y(b.close):null,near=y=>yl!=null&&yl>=0&&yl<=G.H&&Math.abs(y-yl)<18;
  L.forEach(([v,bg],i)=>{const k="q"+(i+1),e=E[k]||(E[k]=(()=>{const n=document.createElement("div");n.className="mdax rr2ax";n.style.cssText=md39Lbl+";width:60px";n.setAttribute("aria-hidden","true");p.appendChild(n);return n})()),y=G.Y(v);
    if(y==null||y<-1||y>G.H+1){md39Sp(e,"display","none");return}md39Tx(e,exPxFmt(v));md39Sp(e,"background",bg);md39Sp(e,"color",rr2Ink(bg));md39Sp(e,"transform","translate("+G.W+"px,"+Math.max(0,Math.min(G.H-18,near(y)?(y<yl?yl-27:yl+9):y-9))+"px)");md39Sp(e,"display","block")})}
/* END MARKET DESK RR2 */

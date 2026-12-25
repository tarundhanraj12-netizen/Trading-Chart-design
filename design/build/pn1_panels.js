/* ---------- MARKET DESK PN1: the right panel (Chart, Week, Calendar: one width, localStorage sfpRpW) and the Chart tab's bottom panel
   (height, sfpBpH) resize by dragging their edge, as the Markets column does (WL1), and hide completely below PN1_HIDE (0 = hidden; sfpRpLast /
   sfpBpLast keep the size before hiding). All CSS on <html> (--pnrw, --pnbh, classes, data-pnr); the chart-width and chart-height limits are in
   the CSS, so nothing is measured in render(). With no key nothing changes. */
var PN1_HIDE=60,PN1=(()=>{const n=s=>{try{const v=localStorage.getItem(s);return v!==null&&/^\d+(\.\d+)?$/.test(v)?Math.round(+v):null}catch(e){return null}};
  const side=(id,axis,key,lk,c)=>{let w=n(key);if(w!==null&&w>0&&w<PN1_HIDE)w=0;return{id,axis,key,lk,c,w,last:n(lk),el:null}};
  return{r:side("pn1r","x","sfpRpW","sfpRpLast","pnr"),b:side("pn1b","y","sfpBpH","sfpBpLast","pnb"),drag:null,raf:0,pr:0}})();
function pn1Save(p){try{if(p.w===null)localStorage.removeItem(p.key);else localStorage.setItem(p.key,String(p.w));if(p.last!==null)localStorage.setItem(p.lk,String(p.last))}catch(e){}}
const pn1View=()=>{const v=S.view==="exec"||S.view==="plan"||S.view==="cal"?S.view:"";return v&&(window.innerWidth||1440)>(v==="cal"?900:860)?v:""};
const pn1Has=(p,v)=>!!v&&(p===PN1.r||v==="exec")&&!(v==="exec"&&S.exFocus);
const pn1Def=(p,v)=>p===PN1.b?190:v==="exec"?290:(window.innerWidth||1440)>=1800?300:256;
const pn1Col=(p,v)=>main.querySelector(p===PN1.b?".exw2 .exbp":v==="exec"?".exw2 .exside":v==="plan"?".wk2.wt .wt-rc":".ec.el .el-rc");
const pn1Centre=(p,v)=>p===PN1.b?[".exw2 .exslot",240]:v==="exec"?[".exw2 .exbox",480]:v==="plan"?[".wk2.wt .wt-main",480]:[".ec.el .el-main",560];
const pn1Folded=(p,v)=>p===PN1.b?!!S.exB:v==="exec"?!S.exSide:!!main.querySelector(v==="plan"?".wk2.wt.wt-rc-off":".ec.el.el-rc-off:not(.el-rc-ovl)");
/* open a panel folded by its own button, with that button (the existing collapse) */
function pn1Unfold(p,v){const b=main.querySelector(p===PN1.b?'.exw2 [data-act="exb"]':v==="exec"?'.exw2 .exstrip [data-act="exside"]':v==="plan"?'.wt-rx[data-wcol="rc"]':'.el-rx[data-c="rc"]');if(b)b.click()}
const pn1Size=(p,c)=>p.axis==="x"?c.width:c.height;
/* the widest / tallest the panel may be now (only asked at the start of a drag) */
function pn1Max(p,v){const col=pn1Col(p,v),[q,min]=pn1Centre(p,v),c=main.querySelector(q),cs=col?pn1Size(p,col.getBoundingClientRect()):0,ms=c?pn1Size(p,c.getBoundingClientRect()):0;
  return cs>0&&ms>0?Math.max(pn1Def(p,v),Math.floor(cs+ms-min)):4000}
/* the Calendar lays itself out from numbers (elLayout): the chosen width, never taking the list under 560 px */
function pn1CalW(def,avail){const w=PN1.r.w;if(w===null||(window.innerWidth||1440)<=900)return def;return w<=def?w:Math.max(def,Math.min(w,Math.floor(avail)))}
/* Today's Focus sits beside the bottom panel (M16); with that panel dragged away it goes into the right panel, as when it is collapsed */
const pn1BpGone=()=>PN1.b.w===0&&pn1View()==="exec";
function pn1Apply(){const v=pn1View(),r=document.documentElement,on=(c,x)=>r.classList.toggle(c,!!x);if(r.getAttribute("data-pnr")!==v)r.setAttribute("data-pnr",v);
  for(const p of [PN1.r,PN1.b]){const e=v?p.w:null,name="--"+p.c+(p===PN1.r?"w":"h");on(p.c+"s",e>0);on(p.c+"h",e===0);
    if(e>0){if(r.style.getPropertyValue(name)!==e+"px")r.style.setProperty(name,e+"px")}else r.style.removeProperty(name)}}
/* the dividers: two elements on <body>, along the right panel's left edge and the bottom panel's top edge (at the window's edge when hidden) */
function pn1Place(){const v=pn1View();for(const p of [PN1.r,PN1.b]){const h=p.el;if(!h)continue;const col=pn1Has(p,v)&&pn1Col(p,v);
    if(!col){h.className="";continue}
    const c=col.getBoundingClientRect(),hid=p.w===0;h.className="on"+(hid?" hid":"")+(PN1.drag&&PN1.drag.p===p?" drag":"");
    if(p===PN1.r){const box=v==="exec"?c:main.getBoundingClientRect();h.style.left=Math.round(Math.min(c.left-3,(window.innerWidth||1440)-6))+"px";h.style.top=Math.round(box.top)+"px";h.style.height=Math.round(box.height)+"px"}
    else{h.style.left=Math.round(c.left)+"px";h.style.width=Math.round(c.width)+"px";h.style.top=Math.round(Math.min(c.top-3,(window.innerHeight||900)-6))+"px"}}}
function pn1Later(){if(!PN1.pr)PN1.pr=requestAnimationFrame(()=>{PN1.pr=0;pn1Place()})}
function pn1Sync(){if(!PN1.r.el)for(const p of [PN1.r,PN1.b]){const h=p.el=document.createElement("div"),what=p===PN1.r?"right panel":"bottom panel";h.id=p.id;h.setAttribute("role","separator");h.setAttribute("aria-orientation",p===PN1.r?"vertical":"horizontal");h.setAttribute("aria-label","Resize the "+what);h.title="Drag to resize the "+what+"; double-click to reset";
    document.body.appendChild(h);h.addEventListener("pointerdown",ev=>pn1Down(ev,p));h.addEventListener("dblclick",()=>pn1Dbl(p))}
  pn1Apply();pn1Later()}
/* the Week lanes and the Calendar list draw to their measured width (the chart follows its box by itself) */
function pn1Redraw(){const v=pn1View();if(v==="plan")wtDraw();else if(v==="cal")elPaint()}
function pn1Down(ev,p){if(ev.button)return;const v=pn1View(),col=pn1Has(p,v)&&pn1Col(p,v);if(!col)return;ev.preventDefault();
  const start=p.w===0?0:pn1Size(p,col.getBoundingClientRect())||p.w||pn1Def(p,v),at=p.axis==="x"?ev.clientX:ev.clientY;
  PN1.drag={p,v,at0:at,at,start,was:p.w,moved:false,max:0};
  try{p.el.setPointerCapture(ev.pointerId)}catch(e){}
  addEventListener("pointermove",pn1Move);addEventListener("pointerup",pn1Up);addEventListener("pointercancel",pn1Up)}
function pn1Move(ev){const d=PN1.drag;if(!d)return;d.at=d.p.axis==="x"?ev.clientX:ev.clientY;
  if(!d.moved){if(Math.abs(d.at-d.at0)<3)return;d.moved=true;document.documentElement.classList.add(d.p===PN1.r?"pn1dr":"pn1db");
    if(pn1Folded(d.p,d.v))pn1Unfold(d.p,d.v);
    if(d.p.w===0){d.p.w=d.p.last||pn1Def(d.p,d.v);pn1Apply();pn1Redraw()}
    d.max=pn1Max(d.p,d.v)}
  if(!PN1.raf)PN1.raf=requestAnimationFrame(pn1Frame)}
/* both panels grow as the pointer moves left / up */
function pn1Frame(){PN1.raf=0;const d=PN1.drag;if(!d||!d.moved)return;const raw=Math.round(d.start-(d.at-d.at0)),w=raw<PN1_HIDE?0:Math.min(raw,d.max);
  if(w===d.p.w)return;d.p.w=w;pn1Apply();pn1Redraw();pn1Place();if(typeof wl1Later==="function")wl1Later()}
function pn1Up(){const d=PN1.drag;if(!d)return;removeEventListener("pointermove",pn1Move);removeEventListener("pointerup",pn1Up);removeEventListener("pointercancel",pn1Up);
  if(PN1.raf){cancelAnimationFrame(PN1.raf);pn1Frame()}
  PN1.drag=null;document.documentElement.classList.remove("pn1dr","pn1db");
  if(d.moved){if(d.p.w===0&&d.was!==0)d.p.last=d.was||(d.start>=PN1_HIDE?Math.round(d.start):pn1Def(d.p,d.v));pn1Save(d.p);if(d.v==="cal")elPaint();if(d.p===PN1.b&&(d.was===0)!==(d.p.w===0))render()}
  pn1Sync()}
/* double-click: hidden -> the size it had; otherwise -> the tab's default */
function pn1Dbl(p){const v=pn1View();if(!pn1Has(p,v))return;if(pn1Folded(p,v))pn1Unfold(p,v);
  const gone=pn1BpGone();
  p.w=p.w===0?p.last:null;pn1Save(p);pn1Apply();if(gone!==pn1BpGone())render();pn1Redraw();pn1Place();if(typeof wl1Later==="function")wl1Later()}
document.addEventListener("click",()=>{if(PN1.r.el)pn1Later()});
window.addEventListener("resize",()=>requestAnimationFrame(()=>{pn1Apply();if(pn1View()==="cal"&&PN1.r.w!==null)elPaint();pn1Place()}));
/* END MARKET DESK PN1 */

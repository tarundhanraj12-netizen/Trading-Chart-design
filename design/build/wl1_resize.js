/* ---------- MARKET DESK WL1: the Markets column (Chart, Week, Calendar) is resizable by dragging its edge, and hides completely when dragged
   narrower than WL1_HIDE. One width for all three tabs: localStorage sfpWlW (no key = each tab's own default, 0 = hidden); sfpWlLast keeps the
   width before hiding. Everything is CSS on <html> (--wl1w, classes, data-wl1), so with no key nothing in the page changes. */
var WL1_HIDE=60,WL1=(()=>{let w=null,last=null;try{const n=s=>{const v=localStorage.getItem(s);return v!==null&&/^\d+(\.\d+)?$/.test(v)?Math.round(+v):null};w=n("sfpWlW");last=n("sfpWlLast")}catch(e){}
  if(w!==null&&w>0&&w<WL1_HIDE)w=0;return{w,last,drag:null,raf:0,pr:0,el:null,eff:null}})();
function wl1Save(){try{if(WL1.w===null)localStorage.removeItem("sfpWlW");else localStorage.setItem("sfpWlW",String(WL1.w));if(WL1.last!==null)localStorage.setItem("sfpWlLast",String(WL1.last))}catch(e){}}
const wl1View=()=>{const v=S.view==="exec"||S.view==="plan"||S.view==="cal"?S.view:"";return v&&(window.innerWidth||1440)>(v==="cal"?900:860)?v:""};
const wl1Def=v=>v==="exec"?212:(window.innerWidth||1440)>=1800?280:236;
/* the column and the content beside it, with the content's own smallest usable width */
const wl1Col=v=>v==="exec"?side:main.querySelector(v==="plan"?".wk2.wt .wt-lc":".ec.el .el-lc");
const wl1Centre=v=>v==="exec"?[main.querySelector(".exbox"),480]:v==="plan"?[main.querySelector(".wk2.wt .wt-main"),480]:[main.querySelector(".ec.el .el-main"),560];
const wl1Folded=v=>v==="exec"?!!S.exL:!!main.querySelector(v==="plan"?".wk2.wt.wt-lc-off":".ec.el.el-lc-off:not(.el-lc-ovl)");
/* the widest the column may be: half the window, and never squeezing the content under its minimum */
function wl1Max(v){const vw=window.innerWidth||1440;let max=Math.floor(vw/2);const col=wl1Col(v),[c,min]=wl1Centre(v),cw=col?col.getBoundingClientRect().width:0,mw=c?c.clientWidth:0;
  if(cw>0&&mw>0&&!wl1Folded(v))max=Math.min(max,Math.floor(cw+mw-min));return Math.max(max,wl1Def(v))}
/* the Calendar lays itself out from numbers (elLayout): the same clamp, from them */
function wl1CalW(def,avail){if(WL1.w===null||(window.innerWidth||1440)<=900)return def;const w=WL1.w;if(w===0)return 0;
  return w<=def?w:Math.max(def,Math.min(w,Math.floor(avail),Math.floor((window.innerWidth||1440)/2)))}
const wl1Abs=()=>WL1.eff!==null&&WL1.eff>=320&&S.view==="exec";
/* put the state on <html>; max is measured once by the caller (not on every frame) */
function wl1Apply(max){const v=wl1View(),r=document.documentElement,w=WL1.w,abs=wl1Abs();if(r.getAttribute("data-wl1")!==v)r.setAttribute("data-wl1",v);
  WL1.eff=!v||w===null?null:w===0?0:Math.min(w,max===undefined?wl1Max(v):max);
  const e=WL1.eff,on=(c,x)=>r.classList.toggle(c,!!x);on("wl1s",e>0);on("wl1h",e===0);on("wl1n1",e>0&&e<190);on("wl1n2",e>0&&e<130);
  if(e>0){const px=e+"px";if(r.style.getPropertyValue("--wl1w")!==px)r.style.setProperty("--wl1w",px)}else r.style.removeProperty("--wl1w");
  if(abs!==wl1Abs()&&$("side").querySelector(".wlb"))wlRefresh()}
/* the divider: one element on <body>, laid along the column's right edge (at the window's edge when hidden) */
function wl1Place(){const v=wl1View(),h=WL1.el;if(!h)return;const col=v&&wl1Col(v);
  if(!col||(v==="exec"&&S.exFocus)){h.className="";return}
  const c=col.getBoundingClientRect(),box=(v==="exec"?col:main).getBoundingClientRect(),hid=WL1.eff===0;
  h.className="on"+(hid?" hid":"")+(WL1.drag?" drag":"");h.style.left=Math.max(0,Math.round(hid?c.left-3:c.right-3))+"px";h.style.top=Math.round(box.top)+"px";h.style.height=Math.round(box.height)+"px"}
function wl1Sync(){if(!WL1.el){const h=WL1.el=document.createElement("div");h.id="wl1h";h.setAttribute("role","separator");h.setAttribute("aria-orientation","vertical");h.setAttribute("aria-label","Resize the markets column");h.title="Drag to resize the markets column; double-click to reset";
    document.body.appendChild(h);h.addEventListener("pointerdown",wl1Down);h.addEventListener("dblclick",wl1Dbl)}
  if(!WL1.drag)wl1Apply();wl1Later()}
function wl1Later(){if(!WL1.pr)WL1.pr=requestAnimationFrame(()=>{WL1.pr=0;wl1Place()})}
/* the Week lanes and the Calendar list draw to their measured width */
function wl1Redraw(){const v=wl1View();if(v==="plan")wtDraw();else if(v==="cal")elPaint()}
/* open a column folded by its own button, with that button (the existing collapse) */
function wl1Unfold(v){const b=v==="exec"?side.querySelector('.lstrip [data-act="exl"]'):main.querySelector(v==="plan"?'.wt-rx[data-wcol="lc"]':'.el-rx[data-c="lc"]');if(b)b.click()}
function wl1Down(ev){if(ev.button)return;const v=wl1View(),col=v&&wl1Col(v);if(!col)return;ev.preventDefault();
  const start=WL1.eff===0?0:col.getBoundingClientRect().width||WL1.eff||(wl1Folded(v)?56:wl1Def(v));
  WL1.drag={v,x0:ev.clientX,x:ev.clientX,start,was:WL1.w,moved:false,max:0};
  try{WL1.el.setPointerCapture(ev.pointerId)}catch(e){}
  addEventListener("pointermove",wl1Move);addEventListener("pointerup",wl1Up);addEventListener("pointercancel",wl1Up)}
function wl1Move(ev){const d=WL1.drag;if(!d)return;d.x=ev.clientX;
  if(!d.moved){if(Math.abs(d.x-d.x0)<3)return;d.moved=true;document.documentElement.classList.add("wl1drag");
    if(wl1Folded(d.v))wl1Unfold(d.v);
    if(WL1.eff===0){WL1.w=WL1.last||wl1Def(d.v);wl1Apply();wl1Redraw()}
    d.max=wl1Max(d.v)}
  if(!WL1.raf)WL1.raf=requestAnimationFrame(wl1Frame)}
function wl1Frame(){WL1.raf=0;const d=WL1.drag;if(!d||!d.moved)return;const raw=Math.round(d.start+d.x-d.x0),w=raw<WL1_HIDE?0:Math.min(raw,d.max);
  if(w===WL1.w&&WL1.eff===w)return;WL1.w=w;wl1Apply(d.max);wl1Redraw();wl1Place()}
function wl1Up(){const d=WL1.drag;if(!d)return;removeEventListener("pointermove",wl1Move);removeEventListener("pointerup",wl1Up);removeEventListener("pointercancel",wl1Up);
  if(WL1.raf){cancelAnimationFrame(WL1.raf);wl1Frame()}
  WL1.drag=null;document.documentElement.classList.remove("wl1drag");
  if(d.moved){if(WL1.w===0&&d.was!==0)WL1.last=d.was||(d.start>=WL1_HIDE?Math.round(d.start):wl1Def(d.v));wl1Save();if(d.v==="cal")elPaint()}
  wl1Sync()}
/* double-click: hidden -> the width it had; otherwise -> the tab's default */
function wl1Dbl(){const v=wl1View();if(!v)return;if(wl1Folded(v))wl1Unfold(v);
  WL1.w=WL1.w===0&&WL1.last&&WL1.last!==wl1Def(v)?WL1.last:null;wl1Save();wl1Apply();if(v==="cal")elPaint();else wl1Redraw();wl1Place()}
window.addEventListener("resize",()=>{if(WL1.w===null){wl1Place();return}requestAnimationFrame(()=>{wl1Apply();if(wl1View()==="cal")elPaint();wl1Place()})});
/* END MARKET DESK WL1 */

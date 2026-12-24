/* MARKET DESK CI1 (T-58): shared pieces for the Chart tab's interactions (CI2 right-click menu, CI3 symbol search, CI4 drawing selection).
   mdMenu  one context-menu / popover component          mdDlg  one centred dialog shell         mdFtb  floating-toolbar grip drag
   mdKeys  one keyboard registry (+ the "any other letter" hook)                                  MDX    slots the features fill
   exAt / exPxFmt / exLastPx  Chart-tab helpers          drwPatch  one undoable, saved change to a drawing
   Nothing here runs per frame or per pointer move: the outside / wheel / resize listeners exist only while a menu is open, and the one
   keydown listener returns at once for keys it does not own. */
const MDX={};/* CI2: MDX.chartMenu(e,at)  CI4: MDX.drawingMenu(e,id,at)  (the Chart tab's contextmenu calls them when they exist) */
const mdIcons={reset:"M3 8a5 5 0 1 0 1.8-3.8M3 2.5v3.2h3.2",copy:"M5.5 5.5h7v8h-7zM3.5 10.5v-8h7",paste:"M5.5 3h5v2h-5zM4 4h8v9.5H4z",bell:"M4 11.5h8l-1-1.5V7a3 3 0 0 0-6 0v3zM6.8 13.5a1.3 1.3 0 0 0 2.4 0",
  plus:"M8 3.5v9M3.5 8h9",cross:"M4 4l8 8M12 4l-8 8",check:"M3.5 8.5l3 3 6-6.5",chev:"M6 3.5l4.5 4.5L6 12.5",lock:"M4.5 7.5h7v5.5h-7zM6 7.5V5.5a2 2 0 0 1 4 0v2",
  unlock:"M4.5 7.5h7v5.5h-7zM6 7.5V5.5a2 2 0 0 1 3.8-.8",table:"M2.5 3.5h11v9h-11zM2.5 7h11M2.5 10h11M6.5 3.5v9",tree:"M3 3.5h3M3 3.5v8h3M3 8h3M8 3h5v2.5H8zM8 7h5v2.5H8zM8 11h5v2.5H8z",
  template:"M3 3h10v10H3zM3 6.5h10M6.5 6.5V13",trash:"M3.5 4.5h9M6.5 4.5V3h3v1.5M4.5 4.5l.5 8.5h6l.5-8.5",eye:"M1.5 8S4 3.8 8 3.8 14.5 8 14.5 8 12 12.2 8 12.2 1.5 8 1.5 8zM8 9.7a1.7 1.7 0 1 0 0-3.4 1.7 1.7 0 0 0 0 3.4z",
  eyeoff:"M2 2l12 12M6.4 4.2A6 6 0 0 1 8 3.8c4 0 6.5 4.2 6.5 4.2a10 10 0 0 1-1.9 2.3M4.2 5.6A10 10 0 0 0 1.5 8S4 12.2 8 12.2c.9 0 1.7-.2 2.4-.5",
  gear:"M8 10.2a2.2 2.2 0 1 0 0-4.4 2.2 2.2 0 0 0 0 4.4zM8 2l.7 1.6 1.7.5 1.5-.8 1.2 1.2-.8 1.5.5 1.7L14 8l-1.6.7-.5 1.7.8 1.5-1.2 1.2-1.5-.8-1.7.5L8 14l-.7-1.6-1.7-.5-1.5.8-1.2-1.2.8-1.5-.5-1.7L2 8l1.6-.7.5-1.7-.8-1.5 1.2-1.2 1.5.8 1.7-.5z",
  layers:"M8 2.5l6 3-6 3-6-3zM2 8.5l6 3 6-3M2 11l6 3 6-3",clone:"M5.5 5.5h7v7h-7zM3.5 10.5v-7h7",order:"M3 5h10M3 8h7M3 11h4",clock:"M8 14a6 6 0 1 0 0-12 6 6 0 0 0 0 12zM8 4.5V8l2.5 1.5",
  buy:"M8 13V3.5M4 7.5l4-4 4 4",sell:"M8 3v9.5M4 8.5l4 4 4-4",line:"M2.5 8h11",grip:"M3.5 3v.01M3.5 8v.01M3.5 13v.01M7.5 3v.01M7.5 8v.01M7.5 13v.01"};
function mdIco(k){if(!k)return"";if(k.charAt(0)==="<")return k;const d=mdIcons[k];return d?'<svg viewBox="0 0 16 16" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+d+'"/></svg>':""}
let mdLay=null;
function mdLayer(){if(!mdLay){mdLay=document.createElement("div");mdLay.id="mdLayer";document.body.appendChild(mdLay);mdLay.addEventListener("pointerover",mdMenu.hover);mdLay.addEventListener("click",mdMenu.click);mdLay.addEventListener("click",mdDlg.click)}return mdLay}
/* ---- mdMenu: open({x,y,items,onClose,owner,focusFirst}) / close(why) / isOpen() ----
   item {id,label,icon,key,act,sub,disabled,checked,danger,sep}; sub is an items array or a function returning one; icon is a key of mdIcons or svg html;
   act runs after the menu has closed; onClose(why) runs once ("act", "esc", "outside", "wheel", "resize", "view", "replace", "key", "api"). */
const mdMenu=(()=>{let L=[],st=null;
  const norm=a=>(typeof a==="function"?a():a||[]).filter(Boolean),stop=e=>{e.preventDefault();e.stopPropagation();e.stopImmediatePropagation()};
  const html=its=>{let h="";its.forEach((it,i)=>{if(it.sep){h+='<div class="mdsep" role="separator"></div>';return}const cb=it.checked!=null;
    h+='<div class="mdi'+(it.disabled?" dis":"")+(it.danger?" dng":"")+'" role="'+(cb?"menuitemcheckbox":"menuitem")+'" data-i="'+i+'"'+(cb?' aria-checked="'+(it.checked?"true":"false")+'"':"")+(it.disabled?' aria-disabled="true"':"")+(it.sub?' aria-haspopup="true"':"")+'><span class="mdic">'+(it.checked?mdIco("check"):mdIco(it.icon))+'</span><span class="mdlb">'+esc(it.label)+'</span>'+(it.key?'<span class="mdky">'+esc(it.key)+'</span>':"")+(it.sub?'<span class="mdch">'+mdIco("chev")+'</span>':"")+'</div>'});return h};
  const make=its=>{const el=document.createElement("div");el.className="mdpop";el.setAttribute("role","menu");el.tabIndex=-1;el.innerHTML=html(its);return el};
  /* kept inside the viewport: flips to the left of the pointer and above it when it would overflow */
  function place(el,x,y){el.style.maxHeight=(innerHeight-8)+"px";el.style.left="0px";el.style.top="0px";const w=el.offsetWidth,h=el.offsetHeight;let px=x,py=y;
    if(px+w>innerWidth-4)px=x-w;if(px<4)px=Math.max(4,innerWidth-4-w);if(py+h>innerHeight-4)py=y-h;if(py<4)py=4;el.style.left=px+"px";el.style.top=py+"px"}
  function placeSub(el,row){el.style.maxHeight=(innerHeight-8)+"px";el.style.left="0px";el.style.top="0px";const r=row.getBoundingClientRect(),w=el.offsetWidth,h=el.offsetHeight;let px=r.right-4,py=r.top-5;
    if(px+w>innerWidth-4)px=r.left-w+4;if(px<4)px=4;if(py+h>innerHeight-4)py=innerHeight-4-h;if(py<4)py=4;el.style.left=px+"px";el.style.top=py+"px"}
  const rowEl=(l,i)=>l.el.querySelector('.mdi[data-i="'+i+'"]');
  function setAct(lv,i){const l=L[lv];if(!l)return;const o=l.act>=0&&rowEl(l,l.act);if(o)o.classList.remove("mdon");l.act=i;const r=i>=0&&rowEl(l,i);if(r){r.classList.add("mdon");if(r.scrollIntoView)r.scrollIntoView({block:"nearest"})}}
  function cutTo(lv){while(L.length>lv+1){L.pop().el.remove()}}
  function openSub(lv,i){const l=L[lv],it=l&&l.items[i];if(!it||!it.sub||it.disabled)return false;cutTo(lv);const its=norm(it.sub);if(!its.length)return false;const el=make(its);mdLayer().appendChild(el);const row=rowEl(l,i);if(row)placeSub(el,row);L.push({el,items:its,act:-1,from:i});return true}
  function step(lv,d){const l=L[lv];if(!l)return;const n=l.items.length;let i=l.act;for(let k=0;k<n;k++){i=i<0?(d>0?0:n-1):(i+d+n)%n;const it=l.items[i];if(it&&!it.sep&&!it.disabled){setAct(lv,i);return}}}
  function run(lv,i){const it=L[lv]&&L[lv].items[i];if(!it||it.sep||it.disabled)return;if(it.sub){if(openSub(lv,i)){step(L.length-1,1)}return}const a=it.act;close("act");if(a)a(it)}
  function keydown(e){const k=e.key;if(k==="Shift"||k==="Alt"||k==="Meta"||k==="Control")return;const lv=L.length-1,l=L[lv];
    if(k==="Escape"){stop(e);close("esc");return}
    if(k==="ArrowDown"){stop(e);step(lv,1);return}if(k==="ArrowUp"){stop(e);step(lv,-1);return}
    if(k==="Home"||k==="End"){stop(e);setAct(lv,-1);step(lv,k==="Home"?1:-1);return}
    if(k==="ArrowRight"){stop(e);const it=l.act>=0&&l.items[l.act];if(it&&it.sub&&openSub(lv,l.act))step(L.length-1,1);return}
    if(k==="ArrowLeft"){stop(e);if(lv>0)cutTo(lv-1);return}
    if(k==="Enter"||k===" "){stop(e);if(l.act>=0)run(lv,l.act);return}
    close("key")}/* any other key closes the menu and goes on to the page, so a shortcut still works */
  const outside=e=>{if(!(e.target&&e.target.closest&&e.target.closest("#mdLayer .mdpop")))close("outside")},wheel=()=>close("wheel"),resize=()=>close("resize"),blur=()=>close("blur");
  function attach(){addEventListener("keydown",keydown,true);addEventListener("pointerdown",outside,true);addEventListener("wheel",wheel,{capture:true,passive:true});addEventListener("resize",resize);addEventListener("blur",blur)}
  function detach(){removeEventListener("keydown",keydown,true);removeEventListener("pointerdown",outside,true);removeEventListener("wheel",wheel,{capture:true});removeEventListener("resize",resize);removeEventListener("blur",blur)}
  function close(why){if(!L.length)return;const s=st;for(const l of L)l.el.remove();L=[];st=null;detach();if(s&&s.onClose){try{s.onClose(why||"api")}catch(e){}}}
  function open(o){close("replace");const its=norm(o&&o.items);if(!its.length)return false;const el=make(its);mdLayer().appendChild(el);place(el,+o.x||0,+o.y||0);L=[{el,items:its,act:-1,from:-1}];st={onClose:o.onClose,owner:o.owner,view:S.view};attach();if(o.focusFirst)step(0,1);return true}
  function hover(e){if(!L.length)return;const row=e.target.closest&&e.target.closest(".mdi"),pop=row&&row.closest(".mdpop");if(!pop)return;const lv=L.findIndex(l=>l.el===pop);if(lv<0)return;const i=+row.dataset.i;
    if(L[lv].act!==i)setAct(lv,i);const it=L[lv].items[i];if(it.sub&&!it.disabled){if(!(L[lv+1]&&L[lv+1].from===i))openSub(lv,i)}else cutTo(lv)}
  function click(e){if(!L.length)return;const row=e.target.closest&&e.target.closest(".mdpop .mdi");if(!row)return;const pop=row.closest(".mdpop"),lv=L.findIndex(l=>l.el===pop);if(lv<0)return;e.stopPropagation();run(lv,+row.dataset.i)}
  return{open,close,hover,click,isOpen:()=>L.length>0,owner:()=>st&&st.owner,sync(){if(L.length&&st.view!==S.view)close("view")},icons:mdIcons}})();
/* ---- mdDlg: open({title,body,w,onClose,owner}) / close(why) / isOpen() / el(); body is html text or a node ---- */
const mdDlg=(()=>{let el=null,bk=null,st=null;
  const typing=t=>!!t&&(t.isContentEditable||/^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName||""));
  function keydown(e){if(mdMenu.isOpen())return;if(e.key==="Escape"){e.preventDefault();e.stopPropagation();e.stopImmediatePropagation();close("esc");return}
    if(e.key==="Tab"&&el){const f=[...el.querySelectorAll('button,input,select,textarea,[tabindex]:not([tabindex="-1"])')].filter(x=>!x.disabled&&x.offsetParent!==null||x===document.activeElement);if(f.length){const a=document.activeElement,i=f.indexOf(a);if(e.shiftKey&&(i<=0)){e.preventDefault();f[f.length-1].focus()}else if(!e.shiftKey&&i===f.length-1){e.preventDefault();f[0].focus()}}}
    if(!typing(e.target))e.stopPropagation()}/* the chart's own keys do not run behind a dialog */
  function open(o){o=o||{};close("replace");mdMenu.close("dlg");const lay=mdLayer();bk=document.createElement("div");bk.className="mddbk";bk.dataset.mdx="bk";
    el=document.createElement("div");el.className="mddlg";el.setAttribute("role","dialog");el.setAttribute("aria-modal","true");el.setAttribute("aria-label",o.title||"Dialog");el.tabIndex=-1;if(o.w)el.style.width=o.w+"px";
    el.innerHTML='<div class="mddh"><span class="mddt">'+esc(o.title||"")+'</span><button type="button" class="mddx" data-mdx="close" aria-label="Close">'+mdIco("cross")+'</button></div><div class="mddb"></div>';
    const b=el.querySelector(".mddb");if(o.body&&o.body.nodeType)b.appendChild(o.body);else b.innerHTML=o.body==null?"":String(o.body);
    lay.appendChild(bk);lay.appendChild(el);st={onClose:o.onClose,owner:o.owner,prev:document.activeElement};addEventListener("keydown",keydown,true);
    const f=el.querySelector("[autofocus],input,textarea,select");(f||el).focus();return el}
  function close(why){if(!el)return;const s=st,p=s&&s.prev;el.remove();bk.remove();el=bk=st=null;removeEventListener("keydown",keydown,true);if(s&&s.onClose){try{s.onClose(why||"api")}catch(e){}}if(p&&p.focus&&document.body.contains(p)){try{p.focus()}catch(e){}}}
  function click(e){const t=e.target.closest&&e.target.closest("[data-mdx]");if(!t||!el)return;if(t.dataset.mdx==="close"||t.dataset.mdx==="bk")close(t.dataset.mdx==="bk"?"outside":"x")}
  return{open,close,click,isOpen:()=>!!el,el:()=>el,body:()=>el&&el.querySelector(".mddb"),owner:()=>st&&st.owner}})();
/* ---- mdFtb: the floating toolbar's grip. mdFtb.drag(gripEl,ftbEl,{bounds,onMove(x,y),onEnd(x,y)}) moves ftbEl (position:absolute in bounds) by left/top, once per frame ---- */
const mdFtb={grip:'<span class="mdgrip" role="separator" aria-label="Move toolbar" title="Drag to move">'+mdIco('<svg viewBox="0 0 10 16" width="10" height="16" fill="currentColor" aria-hidden="true"><circle cx="2.5" cy="3" r="1.2"/><circle cx="7.5" cy="3" r="1.2"/><circle cx="2.5" cy="8" r="1.2"/><circle cx="7.5" cy="8" r="1.2"/><circle cx="2.5" cy="13" r="1.2"/><circle cx="7.5" cy="13" r="1.2"/></svg>')+'</span>',
  drag(grip,ftb,o){o=o||{};grip.addEventListener("pointerdown",e=>{if(e.button)return;e.preventDefault();e.stopPropagation();const r=ftb.getBoundingClientRect(),b=(o.bounds||ftb.offsetParent||document.body).getBoundingClientRect(),dx=e.clientX-r.left,dy=e.clientY-r.top;let pm=null,raf=0,x=r.left-b.left,y=r.top-b.top;
    const apply=()=>{raf=0;if(!pm)return;x=Math.max(0,Math.min(b.width-r.width,pm.clientX-dx-b.left));y=Math.max(0,Math.min(b.height-r.height,pm.clientY-dy-b.top));ftb.style.left=x+"px";ftb.style.top=y+"px";if(o.onMove)o.onMove(x,y)};
    const mv=ev=>{pm=ev;if(!raf)raf=requestAnimationFrame(apply)},up=()=>{removeEventListener("pointermove",mv);removeEventListener("pointerup",up);removeEventListener("pointercancel",up);if(raf){cancelAnimationFrame(raf);apply()}if(o.onEnd)o.onEnd(x,y)};
    addEventListener("pointermove",mv);addEventListener("pointerup",up);addEventListener("pointercancel",up)})}};
/* ---- mdKeys: add(id,{code,alt,shift,meta,ctrl,when,run,label}) / remove(id) / glyph(id) / match(e) / onLetter(fn) ----
   Matches e.code (Option+letter gives an odd e.key on a Mac). Skips: typing in INPUT / TEXTAREA / SELECT / contenteditable, an open dialog, e.defaultPrevented
   (this listener is the last one on document), key repeat, every tab but Chart, and the keys the page owns (f, l, s, Esc, Delete, Backspace, ], \u2318Z, Option+R and
   the Option+tool keys: an entry for one of them only shows its glyph).
   onLetter(fn(e,ch)) is told about a plain letter nothing owns; f, l and s are the page's own keys and never reach it. fn must not preventDefault: the letter
   then lands in whatever input fn focuses. */
const mdKeys=(()=>{const R=new Map(),LH=[],OWN="fls";
  const lab=c=>/^Key[A-Z]$/.test(c)?c.charAt(3):/^Digit\d$/.test(c)?c.charAt(5):({Backspace:"\u232b",Delete:"\u232b",Escape:"Esc",Enter:"\u21b5",Space:"Space",ArrowLeft:"\u2190",ArrowRight:"\u2192",ArrowUp:"\u2191",ArrowDown:"\u2193",BracketLeft:"[",BracketRight:"]",Comma:",",Period:".",Slash:"/",Minus:"-",Equal:"="})[c]||c;
  const hit=(e,d)=>e.code===d.code&&!!e.altKey===!!d.alt&&!!e.shiftKey===!!d.shift&&!!e.metaKey===!!d.meta&&!!e.ctrlKey===!!d.ctrl;
  const typing=t=>!!t&&(t.isContentEditable||/^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName||""));
  /* keys the page already owns: they are display-only here (a registry entry for them shows its glyph but never runs) */
  const owned=e=>{const k=e.key||"";if(e.ctrlKey)return false;if(e.metaKey)return!e.altKey&&k.toLowerCase()==="z";if(e.altKey)return e.code==="KeyR"||!!DT_KEY[e.code];return k==="Escape"||k==="Delete"||k==="Backspace"||k==="]"||(k.length===1&&OWN.indexOf(k.toLowerCase())>=0)};
  function down(e){if(e.defaultPrevented||e.repeat||e.isComposing||S.view!=="exec"||typing(e.target)||mdDlg.isOpen()||owned(e))return;
    for(const [id,d] of R){if(!hit(e,d)||(d.when&&!d.when(e)))continue;e.preventDefault();d.run(e,id);return}
    if(LH.length&&e.key&&e.key.length===1&&/[a-z]/i.test(e.key)&&!e.altKey&&!e.metaKey&&!e.ctrlKey&&OWN.indexOf(e.key.toLowerCase())<0){const H=DRW.hosts.ex;if(H&&(H.tool||H.draft||H.drag||H.place))return;for(const f of LH.slice())f(e,e.key)}}
  return{add(id,d){R.set(id,Object.assign({},d))},owned,remove(id){R.delete(id)},has:id=>R.has(id),
    match(e){for(const [id,d] of R)if(hit(e,d)&&(!d.when||d.when(e)))return id;return null},
    glyph(id){const d=R.get(id);return d?[d.ctrl?"\u2303":"",d.alt?"\u2325":"",d.shift?"\u21e7":"",d.meta?"\u2318":""].filter(Boolean).concat(lab(d.code)).join(" "):""},
    label:id=>(R.get(id)||{}).label||"",onLetter(f){if(typeof f==="function"&&LH.indexOf(f)<0)LH.push(f)},down}})();
document.addEventListener("keydown",mdKeys.down);
/* ---- Chart-tab helpers ---- */
/* the chart under a screen point: x, y in the drawing layer (the svg sits inside the box border, as drwLocal measures; the box when the layer has no size), time (ET-as-UTC seconds, like the drawings), price (rounded to the symbol's tick, like a drawing's), inPlot (not on an axis) */
function exAt(cx,cy){if(!EX.box||!EX.chart||!EX.series)return null;const Hh=DRW.hosts.ex,sr=Hh&&Hh.svg?Hh.svg.getBoundingClientRect():null,r=sr&&sr.width>0?sr:EX.box.getBoundingClientRect(),x=cx-r.left,y=cy-r.top,inPlot=x>=0&&y>=0&&x<(EX.w||r.width-60)&&y<(EX.h||r.height-28);let price=null,time=null;
  try{const p=EX.series.coordinateToPrice(y);if(p!=null&&isFinite(p))price=dkRd(EX.sym,p)}catch(e){}
  try{const H=DRW.hosts.ex,G=H&&drwGeo(H);if(G)time=G.T(x,false);else{const t=EX.chart.timeScale().coordinateToTime(x);if(t!=null)time=t}}catch(e){}
  return{x,y,time,price,inPlot}}
/* a price as the price scale writes it: the series' own formatter (precision = the symbol's decimals) */
function exPxFmt(p){if(p==null||!isFinite(p))return"";try{const f=EX.series&&EX.series.priceFormatter&&EX.series.priceFormatter();if(f&&typeof f.format==="function"){const s=f.format(+p);if(typeof s==="string")return s}}catch(e){}return Number(p).toFixed((DK.data[EX.sym]||{}).dec||2)}
/* a handle for the browser checks (tests/jsdom/ci1_shared.js, tests/perf): the app's state and the shared pieces are block-scoped, so outside code reaches them only through functions */
function mdProbe(){return{S,EX,DK,DRW,MDX,mdMenu,mdDlg,mdFtb,mdKeys,mdIcons}}
function exLastPx(){const b=EX.bars;return b&&b.length?b[b.length-1].close:null}
/* right-click on the chart: the features' handlers, if they exist; otherwise the browser's own menu as before */
function exCtx(e){if(!MDX.chartMenu&&!MDX.drawingMenu)return;const H=DRW.hosts.ex;if(!H||!H.a.ok()||H.tool||H.draft||H.drag||H.place)return;const t=e.target,el=t&&t.closest?t.closest("[data-did]"):null;
  if(el&&H.svg.contains(el)){const id=el.dataset.did;if(MDX.drawingMenu&&dkFind(id)){e.preventDefault();MDX.drawingMenu(e,id,exAt(e.clientX,e.clientY))}return}
  if(!MDX.chartMenu||!t||!t.closest||!(t===H.svg||t.closest(".exch")))return;const at=exAt(e.clientX,e.clientY);if(!at||!at.inPlot)return;e.preventDefault();MDX.chartMenu(e,at)}
/* ---- drawings: optional stored fields hid, z, tfs, lw, ls, txt, tpl (drwList / drwOne read them; a drawing without them is drawn exactly as before) ---- */
/* the line width (1-4) and style (1 dashed, 2 dotted) of a drawing, put on every stroked shape of its SVG (hit areas, handles and fills are left alone) */
function drwStroke(s,lw,ls){const w=lw!=null?Math.max(1,Math.min(4,+lw||1)):null,dash=ls===1?"6 4":ls===2?"1.5 3.5":null;
  return s.replace(/<(?:line|rect|path)\b[^>]*>/g,tag=>{const m=/\sstroke="([^"]*)"/.exec(tag);if(!m||m[1]==="none"||m[1]==="transparent")return tag;
    if(w!=null)tag=/\sstroke-width="[^"]*"/.test(tag)?tag.replace(/(\sstroke-width=")[^"]*"/,"$1"+w+'"'):tag.replace(/\/?>$/,x=>' stroke-width="'+w+'"'+x);
    if(dash)tag=/\sstroke-dasharray="[^"]*"/.test(tag)?tag.replace(/(\sstroke-dasharray=")[^"]*"/,"$1"+dash+'"'):tag.replace(/\/?>$/,x=>' stroke-dasharray="'+dash+'"'+x);return tag})}
/* one change to a drawing or position: the undo snapshot (⌘Z), the change, the usual save, the redraw. fn(o) edits the stored object; msg (optional) is toasted with the undo hint.
   Returns the object, or null when the id is gone. A drawing that becomes hidden is deselected. */
function drwPatch(H,id,fn,msg){const o=dkFind(id);if(!o)return null;dkSnap(id);fn(o);dkPut(o);if(H){if(o.hid&&H.sel===id)H.sel=null;drwBar(H);drwRender(H,true);if(msg&&H.a&&H.a.toast)H.a.toast(msg,true)}else if(msg)toast(msg);return o}
/* MD SLOT CI2 JS */
/* MD SLOT CI3 JS */
/* MD SLOT CI4 JS */
/* END MARKET DESK CI1 JS */

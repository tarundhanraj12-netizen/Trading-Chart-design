/* MARKET DESK SB1: Studies board only. Double-click edits the item under the pointer; copy, cut and paste for every item; groups; the
   Arrange popover; the picture bar (Replace, Crop, Preview). Stored boards only gain the optional fields g (group id) and, on pictures,
   crop:{x,y,w,h} (fractions of the picture). */
/* ---------- edit on double-click. The pointer capture taken in down() makes Chrome send dblclick to the canvas, so look at the point ---------- */
function sbDbl(e){if(!Q.ld||Q.crop)return;const at=document.elementFromPoint&&document.elementFromPoint(e.clientX,e.clientY),t=at&&vp.contains(at)?at:e.target;
  if(t.closest&&t.closest('[contenteditable="true"]'))return;const id=hitItem(t);
  if(id){const it=byId(id);if(it&&it.type!=="img"&&it.type!=="pen"&&it.type!=="arrow"){const pt={x:e.clientX,y:e.clientY};setTimeout(()=>edit(id,pt),20)}return}
  const l=loc(e);create("sticky",toWorld(l.x,l.y))}
function sbCaret(el,pt){let r=null;if(pt&&document.caretRangeFromPoint)r=document.caretRangeFromPoint(pt.x,pt.y);
  if(!r||!el.contains(r.startContainer)){r=document.createRange();r.selectNodeContents(el);r.collapse(false)}else r.collapse(true);
  const s=getSelection();s.removeAllRanges();s.addRange(r)}
/* ---------- groups ---------- */
function sbWhole(ids){const gs=new Set();for(const i of B().items)if(i.g&&ids.has(i.id))gs.add(i.g);if(gs.size)for(const i of B().items)if(gs.has(i.g))ids.add(i.id);return ids}
function sbPick(id,shift){const one=sbWhole(new Set([id]));
  if(shift){const had=Q.sel.has(id);one.forEach(x=>had?Q.sel.delete(x):Q.sel.add(x))}else if(!Q.sel.has(id))Q.sel=one;else sbWhole(Q.sel)}
function sbRegroup(list){const m={};for(const c of list)if(c.g)c.g=m[c.g]||(m[c.g]=uid())}
const sbSelected=()=>B().items.filter(i=>Q.sel.has(i.id));
const sbCanGroup=its=>its.length>1&&!(its[0].g&&its.every(i=>i.g===its[0].g));
function sbGroup(){const its=sbSelected();if(!sbCanGroup(its))return;push();const g=uid();its.forEach(i=>i.g=g);paint();save()}
function sbUngroup(){const its=sbSelected().filter(i=>i.g);if(!its.length)return;push();its.forEach(i=>delete i.g);paint();save()}
/* ---------- align and distribute. A group is one unit; an arrow joined to a card follows it and is not a unit ---------- */
function sbUnits(){const m=new Map();for(const i of sbSelected()){if(!i.g&&i.type==="arrow"&&(i.from||i.to))continue;const k=i.g||i.id;if(!m.has(k))m.set(k,[]);m.get(k).push(i)}
  return[...m.values()].map(its=>({its,b:bounds(its)}))}
function sbShift(it,dx,dy){if(it.pts)it.pts=it.pts.map(p=>[f1(p[0]+dx),f1(p[1]+dy)]);else{it.x=Math.round(it.x+dx);it.y=Math.round(it.y+dy)}}
function sbArrange(how){const U=sbUnits(),dist=how==="dh"||how==="dv";if(U.length<(dist?3:2))return;const moves=[];
  if(dist){const x=how==="dh",p=x?"x":"y",s=x?"w":"h";U.sort((a,b)=>a.b[p]+a.b[s]/2-(b.b[p]+b.b[s]/2));
    const a=U[0].b,z=U[U.length-1].b,gap=(z[p]+z[s]-a[p]-U.reduce((n,u)=>n+u.b[s],0))/(U.length-1);let at=a[p]+a[s]+gap;
    for(const u of U.slice(1,-1)){moves.push([u,x?at-u.b.x:0,x?0:at-u.b.y]);at+=u.b[s]+gap}}
  else{const x1=Math.min(...U.map(u=>u.b.x)),y1=Math.min(...U.map(u=>u.b.y)),x2=Math.max(...U.map(u=>u.b.x+u.b.w)),y2=Math.max(...U.map(u=>u.b.y+u.b.h));
    for(const u of U){const b=u.b;moves.push([u,how==="l"?x1-b.x:how==="c"?(x1+x2)/2-b.x-b.w/2:how==="r"?x2-b.x-b.w:0,how==="t"?y1-b.y:how==="m"?(y1+y2)/2-b.y-b.h/2:how==="b"?y2-b.y-b.h:0])}}
  if(!moves.some(m=>Math.abs(m[1])>.5||Math.abs(m[2])>.5))return;push();for(const [u,dx,dy] of moves)for(const i of u.its)sbShift(i,dx,dy);paint();save()}
/* ---------- the group's own frame and resize handle: every member scales from the top left ---------- */
let gbox=null,abtn=null,apop=null;
function sbScale(snap,s){const b=bounds(snap),X=x=>b.x+(x-b.x)*s,Y=y=>b.y+(y-b.y)*s;
  for(const o of snap){const it=byId(o.id);if(!it)continue;if(o.pts)it.pts=o.pts.map(p=>[f1(X(p[0])),f1(Y(p[1]))]);
    else{it.x=Math.round(X(o.x));it.y=Math.round(Y(o.y));it.w=Math.round(o.w*s);it.h=Math.round(o.h*s)}}}
function sbGroupDown(e){e.stopPropagation();e.preventDefault();const ids=new Set(Q.sel),before=JSON.stringify(B().items),snap=sbSelected().map(i=>JSON.parse(JSON.stringify(i)));if(!snap.length)return;
  /* the arrows' drawn ends, so joined ones don't stretch the frame */
  const b=bounds(sbSelected()),l0=loc(e),p0=toWorld(l0.x,l0.y);let moved=false;
  const min=Math.max(.1,...snap.filter(o=>!o.pts).map(o=>Math.min(1,20/Math.max(1,Math.min(o.w,o.h)))));
  const mv=ev=>{const l=loc(ev),p=toWorld(l.x,l.y),s=Math.max(min,1+((p.x-p0.x)*b.w+(p.y-p0.y)*b.h)/(b.w*b.w+b.h*b.h||1));moved=true;Q.sel=ids;sbScale(snap,s);paint()};
  const done=()=>{removeEventListener("pointermove",mv);removeEventListener("pointerup",done);removeEventListener("pointercancel",done);
    if(moved&&JSON.stringify(B().items)!==before){Q.undo.push(before);if(Q.undo.length>100)Q.undo.shift();Q.redo=[];save();paint()}};
  addEventListener("pointermove",mv);addEventListener("pointerup",done);addEventListener("pointercancel",done)}
/* ---------- the Arrange button and popover ---------- */
const SBA=[["l","Align left",'<path d="M4 3v18"/><path d="M8 7h12M8 16h7"/>'],["c","Align centre",'<path d="M12 3v18"/><path d="M5 7h14M8 16h8"/>'],["r","Align right",'<path d="M20 3v18"/><path d="M4 7h12M9 16h7"/>'],
  ["t","Align top",'<path d="M3 4h18"/><path d="M7 8v12M16 8v7"/>'],["m","Align middle",'<path d="M3 12h18"/><path d="M7 5v14M16 8v8"/>'],["b","Align bottom",'<path d="M3 20h18"/><path d="M7 4v12M16 9v7"/>'],
  ["dh","Distribute horizontally",'<path d="M4 3v18M20 3v18"/><path d="M12 7v10"/>'],["dv","Distribute vertically",'<path d="M3 4h18M3 20h18"/><path d="M7 12h10"/>']];
function sbArrUi(){if(!gbox||!B())return;const its=sbSelected(),busy=Q.crop||Q.drag&&Q.drag.moved,grp=its.some(i=>i.g);R.classList.toggle("grp",grp);
  const one=its.length>1&&its[0].g&&its.every(i=>i.g===its[0].g),v=B().view;
  if(one&&!Q.crop){const b=bounds(its);if(gbox.parentNode!==world)world.appendChild(gbox);Object.assign(gbox.style,{display:"block",left:b.x+"px",top:b.y+"px",width:b.w+"px",height:b.h+"px"});gbox.style.setProperty("--k",String(1/v.z))}else gbox.style.display="none";
  const key=its.length>1&&!busy?its.map(i=>i.id).join():"";if(key!==Q.arrKey){Q.arr=false;Q.arrKey=key}
  if(!key){abtn.style.display=apop.style.display="none";return}
  const b=bounds(its),x=(b.x+b.w/2)*v.z+v.x,y=Math.max(54,Math.min(vh()-106,(b.y+b.h)*v.z+v.y+12));
  abtn.style.display="grid";abtn.style.left=Math.max(8,Math.min(vw()-42,x-17))+"px";abtn.style.top=y+"px";abtn.setAttribute("aria-expanded",String(!!Q.arr));
  if(!Q.arr){apop.style.display="none";return}
  const n=sbUnits().length,bt=([k,t,p])=>'<button class="tb" type="button" data-ar="'+k+'" title="'+t+'" aria-label="'+t+'"'+(n<(k[0]==="d"?3:2)?" disabled":"")+'>'+ic(p)+'</button>';
  apop.innerHTML='<b>Align</b><div class="seg">'+SBA.slice(0,6).map(bt).join("")+'</div><b>Distribute</b><div class="seg">'+SBA.slice(6).map(bt).join("")+'</div><b>Group</b><div class="seg">'+
    '<button class="pill" type="button" data-ar="group" title="Group (\u2318G)"'+(sbCanGroup(its)?"":" disabled")+'>Group</button><button class="pill" type="button" data-ar="ungroup" title="Ungroup (\u21e7\u2318G)"'+(grp?"":" disabled")+'>Ungroup</button></div>';
  apop.style.display="flex";const w=apop.offsetWidth||232,h=apop.offsetHeight||190;
  apop.style.left=Math.max(8,Math.min(vw()-w-8,x-w/2))+"px";apop.style.top=(y+42+h>vh()-66?Math.max(8,y-h-8):y+42)+"px"}
/* ---------- copy, cut, paste ---------- */
const SBT="application/x-md-board-items";
const sbBusy=t=>{const a=document.activeElement;return S.view!=="study"||!R||!Q.ld||Q.crop||Q.pv||[t,a].some(x=>x&&x.nodeType===1&&(/^(INPUT|TEXTAREA)$/.test(x.tagName)||x.isContentEditable||x.closest('[contenteditable="true"]')||typeof aiEl!=="undefined"&&aiEl&&aiEl.contains(x)))};
function sbCopy(cut,cd){const its=sbSelected();if(!its.length)return false;const ids=new Set(its.map(i=>i.id));
  const list=its.map(i=>{const c=JSON.parse(JSON.stringify(i));if(c.type==="arrow"){c.pts=arrowPts(i).map(p=>[f1(p[0]),f1(p[1])]);if((c.from&&!ids.has(c.from))||(c.to&&!ids.has(c.to))){c.from=null;c.to=null}}return c});
  const text=its.map(i=>i.text||"").filter(Boolean).join("\n\n");Q.clip={token:uid(),items:JSON.stringify(list),text,n:{},at:null,sys:false};
  if(cd){try{cd.setData("text/plain",text);cd.setData(SBT,Q.clip.token);Q.clip.sys=true}catch(e){}}
  else if(text&&navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(text).catch(()=>{});
  if(cut){push();delSel();paint();save()}return true}
function sbCopyEv(e){if(sbBusy(e.target))return;const s=window.getSelection&&getSelection();if(s&&!s.isCollapsed&&String(s)&&!R.contains(s.anchorNode))return;
  Q.fired=true;if(sbCopy(e.type==="cut",e.clipboardData))e.preventDefault()}
function sbCopyKey(cut){Q.fired=false;try{if(document.execCommand)document.execCommand(cut?"cut":"copy")}catch(e){}if(!Q.fired)sbCopy(cut,null)}
function sbPasteEv(e){if(sbBusy(e.target)||!Q.clip)return;const cd=e.clipboardData;let mine=false,img=false,n=0;
  if(cd){for(const it of cd.items||[])if(it.kind==="file"&&/^image\//.test(it.type))img=true;n=(cd.types||[]).length;mine=cd.getData(SBT)===Q.clip.token}
  if(img||!(mine||!n||!Q.clip.sys&&Q.clip.text&&cd.getData("text/plain")===Q.clip.text))return;e.preventDefault();sbPaste()}
function sbPaste(){const list=JSON.parse(Q.clip.items);if(!list.length)return;const map={};for(const c of list){const id=uid();map[c.id]=id;c.id=id}
  for(const c of list)if(c.type==="arrow"){c.from=c.from&&map[c.from]||null;c.to=c.to&&map[c.to]||null}
  sbRegroup(list);const shift=(dx,dy)=>list.forEach(c=>sbShift(c,dx,dy));
  let x1=Infinity,y1=Infinity,x2=-Infinity,y2=-Infinity;for(const i of list)for(const [x,y] of i.pts||[[i.x,i.y],[i.x+i.w,i.y+i.h]]){x1=Math.min(x1,x);y1=Math.min(y1,y);x2=Math.max(x2,x);y2=Math.max(y2,y)}
  const cx=(x1+x2)/2,cy=(y1+y2)/2;
  if(Q.ptr){const p=toWorld(Q.ptr.x,Q.ptr.y),at=Q.cur+":"+Q.ptr.x+","+Q.ptr.y,k=Q.clip.at===at?Q.clip.k+1:0;Q.clip.at=at;Q.clip.k=k;shift(p.x-cx+20*k,p.y-cy+20*k)}
  else{const k=Q.clip.n[Q.cur]=(Q.clip.n[Q.cur]||0)+1,a=toWorld(0,0),z=toWorld(vw(),vh());
    if(x1+20*k>z.x||y1+20*k>z.y||x2+20*k<a.x||y2+20*k<a.y)shift((a.x+z.x)/2-cx+20*k,(a.y+z.y)/2-cy+20*k);else shift(20*k,20*k)}
  push();B().items.push(...list);Q.sel=new Set(list.map(i=>i.id));setTool("select");paint();save()}
/* ---------- keys: crop and preview first, then group, copy, cut ---------- */
function sbKeys(e){const k=(e.key||"").toLowerCase(),m=e.metaKey||e.ctrlKey;
  if(Q.pv){if(k==="escape"){e.preventDefault();sbPreviewClose()}else if(k!=="tab")e.preventDefault();return true}
  if(Q.crop){if(k==="escape"){e.preventDefault();sbCropEnd(false)}else if(k==="enter"){e.preventDefault();sbCropEnd(true)}else if(m&&k==="z")e.preventDefault();return true}
  if(k==="escape"&&Q.arr){Q.arr=false;sbArrUi();return true}
  if(!m||e.altKey||sbBusy(e.target))return false;
  if(k==="g"){e.preventDefault();e.shiftKey?sbUngroup():sbGroup();return true}
  if(!e.shiftKey&&(k==="c"||k==="x")&&Q.sel.size){const s=window.getSelection&&getSelection();if(s&&!s.isCollapsed&&String(s))return false;e.preventDefault();sbCopyKey(k==="x");return true}
  return false}
/* ---------- the picture bar ---------- */
let pbar=null,pfile=null;
const SBI={rep:'<path d="M4 8a8 8 0 0 1 14-2l2 2M20 3v5h-5M20 16a8 8 0 0 1-14 2l-2-2M4 21v-5h5"/>',crop:'<path d="M7 2v15h15M2 7h15v15"/>',eye:'<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z"/><circle cx="12" cy="12" r="3"/>',arr:'<path d="M4 4v16"/><rect x="8" y="6" width="12" height="4" rx="1"/><rect x="8" y="14" width="8" height="4" rx="1"/>'};
const sbOne=()=>{if(Q.sel.size!==1)return null;const it=byId([...Q.sel][0]);return it&&it.type==="img"?it:null};
function sbBar(){if(!pbar||!B())return;sbArrUi();const it=Q.crop?byId(Q.crop.id):sbOne();if(!it||Q.drag&&Q.drag.moved){pbar.style.display="none";return}
  const on=Q.crop?"crop":"pic";if(pbar.dataset.m!==on){pbar.dataset.m=on;const bt=(k,t,i,p)=>'<button class="tb" type="button" data-pic="'+k+'" title="'+t+'" aria-label="'+t+'"'+(p?' aria-pressed="true"':'')+'>'+ic(SBI[i])+'</button>';
    pbar.innerHTML=Q.crop?bt("crop","Apply crop (Enter)","crop",true)+'<button class="pill" type="button" data-pic="reset">Reset crop</button>':bt("replace","Replace image","rep")+bt("crop","Crop","crop")+bt("preview","Preview","eye")}
  const v=B().view,b=Q.crop?Q.crop.r:it;pbar.style.display="flex";const w=pbar.offsetWidth||120;
  pbar.style.left=Math.max(8,Math.min(vw()-w-8,(b.x+b.w/2)*v.z+v.x-w/2))+"px";pbar.style.top=Math.max(54,Math.min(vh()-110,(b.y+b.h)*v.z+v.y+12))+"px"}
async function sbReplace(f){const id=Q.rep,bid=Q.cur;Q.rep=null;if(!f||!id||Q.err)return;const s=await sbStore(f);if(!s)return;const it=Q.cur===bid&&byId(id);if(!it)return;
  push();it.src=s.src;if(s.nw&&s.nh)it.h=Math.round(it.w*s.nh/s.nw);delete it.crop;delete it.cap;paint();save()}
/* crop styles: the picture inside its box; without crop the stylesheet's own rules apply */
function sbCropCss(it){const c=it.crop;return c&&c.w>0&&c.h>0?"position:absolute;max-width:none;object-fit:fill;width:"+100/c.w+"%;height:"+100/c.h+"%;left:"+(-c.x/c.w*100)+"%;top:"+(-c.y/c.h*100)+"%":""}
function sbCropStyle(it,el){const im=el.querySelector("img"),css=sbCropCss(it);if((im.getAttribute("style")||"")!==css){const hid=im.hidden;if(css)im.setAttribute("style",css);else im.removeAttribute("style");im.hidden=hid}}
/* ---------- crop mode ---------- */
function sbCropStart(){const it=sbOne();if(!it||Q.crop)return;const el=world.querySelector('.it[data-id="'+CSS.escape(it.id)+'"]'),im=el&&el.querySelector("img"),src=srcOf(it.src);if(!el||!src)return;
  let F;const c=it.crop;
  if(c){const w=it.w/c.w,h=it.h/c.h;F={x:it.x-c.x*w,y:it.y-c.y*h,w,h}}
  else{const nw=im.naturalWidth,nh=im.naturalHeight,s=nw&&nh?Math.min(it.w/nw,it.h/nh):0,w=s?nw*s:it.w,h=s?nh*s:it.h;F={x:it.x+(it.w-w)/2,y:it.y+(it.h-h)/2,w,h}}
  const r=c?{x:it.x,y:it.y,w:it.w,h:it.h}:{...F},box=document.createElement("div");box.className="crop";
  box.innerHTML='<img class="ghost" alt=""><div class="win"><img alt=""></div>'+["nw","n","ne","e","se","s","sw","w"].map(k=>'<span class="ch '+k+'" data-h="'+k+'"></span>').join("");
  box.querySelectorAll("img").forEach(i=>i.src=src);Q.crop={id:it.id,F,r,r0:{...r},el:box};el.style.visibility="hidden";world.appendChild(box);
  box.addEventListener("pointerdown",sbCropDown);sbCropDraw();placeCtx()}
function sbCropDraw(){const C=Q.crop;if(!C)return;const {F,r,el}=C,px=(n,o)=>Object.assign(n.style,{left:o.x+"px",top:o.y+"px",width:o.w+"px",height:o.h+"px"});
  px(el.querySelector(".ghost"),F);px(el.querySelector(".win"),r);px(el.querySelector(".win img"),{x:F.x-r.x,y:F.y-r.y,w:F.w,h:F.h});el.style.setProperty("--k",String(1/B().view.z));
  el.querySelectorAll(".ch").forEach(h=>{const k=h.dataset.h;h.style.left=(r.x+(k.includes("w")?0:k.includes("e")?r.w:r.w/2))+"px";h.style.top=(r.y+(k.includes("n")?0:k.includes("s")?r.h:r.h/2))+"px"})}
function sbCropDown(e){e.stopPropagation();e.preventDefault();const k=e.target.dataset&&e.target.dataset.h;if(!k||!Q.crop)return;
  const C=Q.crop,l0=loc(e),p0=toWorld(l0.x,l0.y),r0={...C.r},F=C.F,MIN=20,cl=(v,a,b)=>Math.max(a,Math.min(b,v));
  const mv=ev=>{if(Q.crop!==C)return;const l=loc(ev),p=toWorld(l.x,l.y),dx=p.x-p0.x,dy=p.y-p0.y;let x1=r0.x,y1=r0.y,x2=r0.x+r0.w,y2=r0.y+r0.h;
    if(k.includes("w"))x1=cl(x1+dx,F.x,x2-MIN);if(k.includes("e"))x2=cl(x2+dx,x1+MIN,F.x+F.w);if(k.includes("n"))y1=cl(y1+dy,F.y,y2-MIN);if(k.includes("s"))y2=cl(y2+dy,y1+MIN,F.y+F.h);
    C.r={x:x1,y:y1,w:x2-x1,h:y2-y1};sbCropDraw();sbBar()};
  const done=()=>{removeEventListener("pointermove",mv);removeEventListener("pointerup",done);removeEventListener("pointercancel",done)};
  addEventListener("pointermove",mv);addEventListener("pointerup",done);addEventListener("pointercancel",done)}
function sbCropEnd(apply){const C=Q.crop;if(!C)return;Q.crop=null;C.el.remove();const it=byId(C.id),el=it&&world.querySelector('.it[data-id="'+CSS.escape(it.id)+'"]');if(el)el.style.visibility="";
  if(apply&&it&&["x","y","w","h"].some(k=>Math.abs(C.r[k]-C.r0[k])>.5)){const {F,r}=C,q=n=>Math.round(n*1e5)/1e5,c={x:q((r.x-F.x)/F.w),y:q((r.y-F.y)/F.h),w:q(r.w/F.w),h:q(r.h/F.h)};
    push();if(c.x<.002&&c.y<.002&&c.w>.998&&c.h>.998)delete it.crop;else it.crop=c;Object.assign(it,{x:Math.round(r.x),y:Math.round(r.y),w:Math.round(r.w),h:Math.round(r.h)});save()}
  paint()}
/* ---------- preview ---------- */
function sbPreview(){const it=sbOne(),src=it&&srcOf(it.src);if(!src||Q.pv)return;const o=document.createElement("div");o.className="pv";o.setAttribute("role","dialog");o.setAttribute("aria-label","Picture preview");
  const im=document.createElement("img");im.alt=it.cap||"";im.src=src;
  if(it.crop){const f=document.createElement("div");f.className="pvc";const ar=it.w/it.h;f.style.width="min(94vw, calc(94vh * "+ar+"))";f.style.aspectRatio=String(ar);im.setAttribute("style",sbCropCss(it));f.appendChild(im);o.appendChild(f)}else o.appendChild(im);
  o.addEventListener("click",sbPreviewClose);o.addEventListener("wheel",e=>e.preventDefault(),{passive:false});Q.pv=o;R.appendChild(o)}
function sbPreviewClose(){if(Q.pv){Q.pv.remove();Q.pv=null}}
function sbClose(){sbPreviewClose();sbCropEnd(true);Q.ptr=null;Q.arr=false}
function sbWire(){
  const mk=(tag,cls,label)=>{const n=document.createElement(tag);n.className=cls;if(label){n.setAttribute("aria-label",label);n.title=label}R.appendChild(n);return n};
  pbar=mk("div","ctx pbar");pbar.setAttribute("role","toolbar");pbar.setAttribute("aria-label","Picture");
  apop=mk("div","apop");apop.setAttribute("role","dialog");apop.setAttribute("aria-label","Arrange");
  abtn=mk("button","abtn","Arrange");abtn.type="button";abtn.innerHTML=ic(SBI.arr);
  gbox=document.createElement("div");gbox.className="gbox";gbox.innerHTML='<span class="gh"></span>';gbox.firstChild.addEventListener("pointerdown",sbGroupDown);
  pfile=mk("input","rfile");pfile.type="file";pfile.accept="image/*";pfile.hidden=true;pfile.setAttribute("data-sb","rfile");
  pfile.addEventListener("change",async()=>{const f=pfile.files&&pfile.files[0];await sbReplace(f);pfile.value=""});
  for(const n of [pbar,apop,abtn])n.addEventListener("pointerdown",e=>e.stopPropagation());
  pbar.addEventListener("click",e=>{const b=e.target.closest("[data-pic]");if(!b)return;const k=b.dataset.pic;
    if(k==="replace"){const it=sbOne();if(it){Q.rep=it.id;pfile.click()}}else if(k==="preview")sbPreview();
    else if(k==="crop")Q.crop?sbCropEnd(true):sbCropStart();else if(k==="reset"&&Q.crop){Q.crop.r={...Q.crop.F};sbCropDraw();sbBar()}});
  abtn.addEventListener("click",()=>{Q.arr=!Q.arr;sbArrUi()});
  apop.addEventListener("click",e=>{const b=e.target.closest("[data-ar]");if(!b||b.disabled)return;const k=b.dataset.ar;k==="group"?sbGroup():k==="ungroup"?sbUngroup():sbArrange(k);sbArrUi()});
  /* a press anywhere else applies the crop; on the canvas the press does nothing more */
  R.addEventListener("pointerdown",e=>{if(Q.arr&&!apop.contains(e.target)&&!abtn.contains(e.target)){Q.arr=false;sbArrUi()}
    if(!Q.crop||Q.crop.el.contains(e.target)||pbar.contains(e.target))return;sbCropEnd(true);if(vp.contains(e.target)){e.stopPropagation();e.preventDefault()}},true);
  vp.addEventListener("pointermove",e=>{Q.ptr=loc(e)});vp.addEventListener("pointerleave",()=>{Q.ptr=null});
  document.addEventListener("copy",sbCopyEv);document.addEventListener("cut",sbCopyEv);document.addEventListener("paste",sbPasteEv)}
/* END MARKET DESK SB1 */

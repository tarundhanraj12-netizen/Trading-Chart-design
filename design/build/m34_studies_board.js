/* MARKET DESK M34 (T-48): the Studies tab is a freeform board, after his own SFP Board page. Boards: {id, name, items[], view{x,y,z}}.
   Items: sticky {x,y,w,h,text,color}, text {x,y,w,h,text,color}, shape {shape:"rect"|"ellipse",x,y,w,h,text,color},
   img {x,y,w,h,src:"fs:<rel>"|"blob:<key>",cap}, pen {pts[[x,y]],color,wd}, arrow {pts[[x,y],[x,y]],from,to,color}.
   Mac app: <folder>/studies/boards.json, pictures in studies/board/, a copy of the file as it was in studies/backups/boards-<NY date>.json
   before the day's first change; a file that can't be read is never written over. Without file access: IndexedDB "md-studies-board".
   The M24/M30 views and their data (studies/studies.json, studynotes, playbook) are left as they are. */
const SB=(()=>{
const STK=["#fde68a","#bbf7d0","#bfdbfe","#fbcfe8","#fed7aa","#e9d5ff"],INK=["","#3aa8ff","#ff5f57","#2fbf8f","#f5a524","#8e8e93"];
const Q={boards:{},cur:null,tool:"select",sel:new Set(),undo:[],redo:[],drag:null,space:false,drawer:false,mode:"",raw:null,bk:"",err:"",t:0,busy:false,again:false,fail:0,ld:false,loading:false,ask:false,wk:"",a:"",ex:{}};
const BL={},uid=()=>Date.now().toString(36)+Math.random().toString(36).slice(2,7);
let R=null,vp,world,ink,ctxEl,marq,noteEl,zl,bsel,drw,hint,tl,idb=null;
const B=()=>Q.boards[Q.cur],$r=s=>R.querySelector(s);
const vw=()=>vp.clientWidth||1200,vh=()=>vp.clientHeight||760;
const loc=e=>{const r=vp.getBoundingClientRect();return{x:e.clientX-r.left,y:e.clientY-r.top}};
const ic=p=>'<svg viewBox="0 0 24 24" aria-hidden="true">'+p+'</svg>';
const IC={select:'<path d="M6 3.5l12.5 7.2-5.6 1.4-2.6 5.4z"/>',hand:'<path d="M8.5 12.5V6a1.5 1.5 0 0 1 3 0v5.5m0-6.5V4.5a1.5 1.5 0 0 1 3 0v7m0-5a1.5 1.5 0 0 1 3 0v7.2a6.8 6.8 0 0 1-6.8 6.8h-.6a5.8 5.8 0 0 1-4.6-2.3l-2.3-3a1.5 1.5 0 0 1 2.3-1.9l1.6 1.7"/>',
 sticky:'<path d="M5 4h14v10.5L13.5 20H5z"/><path d="M13.5 20v-5.5H19"/>',text:'<path d="M5.5 7V4.5h13V7M12 4.5v15M9 19.5h6"/>',rect:'<rect x="4" y="5.5" width="16" height="13" rx="2"/>',ellipse:'<ellipse cx="12" cy="12" rx="8.5" ry="6.5"/>',
 arrow:'<path d="M5 19L19 5M10.5 5H19v8.5"/>',pen:'<path d="M4.5 19.5l4-1L19 8a2.1 2.1 0 0 0-3-3L5.5 15.5z"/><path d="M14.5 6.5l3 3"/>',img:'<rect x="3.5" y="5" width="17" height="14" rx="2"/><circle cx="9" cy="10" r="1.6"/><path d="M20.5 16l-5-5-8.5 8"/>',
 undo:'<path d="M9 14L4 9l5-5"/><path d="M4 9h10.5a5.5 5.5 0 0 1 0 11H11"/>',redo:'<path d="M15 14l5-5-5-5"/><path d="M20 9H9.5a5.5 5.5 0 0 0 0 11H13"/>',
 minus:'<path d="M6 12h12"/>',plus:'<path d="M12 6v12M6 12h12"/>',fit:'<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>',close:'<path d="M6 6l12 12M18 6L6 18"/>',
 front:'<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M4 16V5a1 1 0 0 1 1-1h11"/>',back:'<rect x="4" y="4" width="12" height="12" rx="2"/><path d="M20 8v11a1 1 0 0 1-1 1H8"/>',
 dup:'<rect x="8" y="8" width="12" height="12" rx="2"/><rect x="4" y="4" width="12" height="12" rx="2"/>',del:'<path d="M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13"/>'};
const TOOLS=[["select","Select (V)"],["hand","Hand (H, or hold Space)"],["sticky","Sticky note (S)"],["text","Text (T)"],["rect","Rectangle (R)"],["ellipse","Ellipse (O)"],["arrow","Arrow (A)"],["pen","Pen (P)"]];
const HTML='<div class="vp" data-sb="vp"><div class="world" data-sb="world"><svg class="ink" data-sb="ink"></svg></div></div>'+
 '<p class="hint" data-sb="hint" hidden>Double-click anywhere for a sticky note<br>Paste or drop a chart \u00b7 S sticky \u00b7 T text \u00b7 A arrow \u00b7 P pen</p>'+
 '<div class="tl" data-sb="tl"><select class="pill" data-sb="boards" aria-label="Board"></select></div>'+
 '<div class="tr"><button type="button" class="pill" data-sb="drawer" aria-expanded="false" title="Your week\u2019s charts and plan">Week</button></div>'+
 '<div class="bar" role="toolbar" aria-label="Board tools">'+TOOLS.map(([k,t])=>'<button type="button" class="tb" data-tool="'+k+'" title="'+t+'" aria-label="'+t+'" aria-pressed="false">'+ic(IC[k])+'</button>').join("")+
 '<button type="button" class="tb" data-sb="imgbtn" title="Add a picture" aria-label="Add a picture">'+ic(IC.img)+'</button><span class="sep"></span>'+
 '<button type="button" class="tb" data-sb="undo" title="Undo (\u2318Z)" aria-label="Undo">'+ic(IC.undo)+'</button><button type="button" class="tb" data-sb="redo" title="Redo (\u21e7\u2318Z)" aria-label="Redo">'+ic(IC.redo)+'</button></div>'+
 '<div class="zm"><button type="button" class="tb" data-sb="zout" title="Zoom out" aria-label="Zoom out">'+ic(IC.minus)+'</button><span data-sb="zl">100%</span><button type="button" class="tb" data-sb="zin" title="Zoom in" aria-label="Zoom in">'+ic(IC.plus)+'</button><button type="button" class="tb" data-sb="zfit" title="Fit the board (\u21e71)" aria-label="Fit the board">'+ic(IC.fit)+'</button></div>'+
 '<p class="note" data-sb="note"></p><div class="ctx" data-sb="ctx" role="toolbar" aria-label="Selection"></div><div class="marq" data-sb="marq"></div>'+
 '<aside class="drw" data-sb="drw" aria-label="Your week"></aside><input type="file" accept="image/*" multiple hidden data-sb="file">';
/* ---------- storage ---------- */
const PATH=()=>full("studies/boards.json");
const fileMode=()=>!!(desk&&desk.fs&&fsOn);
function idbOpen(){return new Promise(r=>{try{if(!window.indexedDB)return r(null);const q=indexedDB.open("md-studies-board",1);q.onupgradeneeded=()=>{q.result.createObjectStore("kv");q.result.createObjectStore("blobs")};q.onsuccess=()=>r(idb=q.result);q.onerror=()=>r(null)}catch(e){r(null)}})}
const idbDo=(st,mode,fn)=>new Promise(r=>{if(!idb)return r(null);try{const t=idb.transaction(st,mode),q=fn(t.objectStore(st));q.onsuccess=()=>r(q.result);q.onerror=()=>r(null)}catch(e){r(null)}});
function take(j){const o={};for(const [k,b] of Object.entries(j&&j.boards||{}))if(b&&typeof b==="object")o[k]={id:k,name:String(b.name||"Board"),items:Array.isArray(b.items)?b.items.filter(i=>i&&typeof i==="object"&&i.id):[],view:Object.assign({x:0,y:0,z:1},b.view||{})};Q.boards=o;Q.cur=j&&o[j.cur]?j.cur:null}
async function load(){if(Q.ld||Q.loading)return;Q.loading=true;
  if(fileMode()){Q.mode="file";let txt=null;
    try{if(await desk.fs.exists(PATH()))txt=await desk.fs.readFile(PATH(),"utf8")}catch(e){Q.err="Couldn\u2019t read your boards file ("+PATH()+"). Nothing was changed, and changes made now aren\u2019t saved."}
    if(txt!=null&&!Q.err){let j=null;try{j=JSON.parse(txt)}catch(e){}if(!j||typeof j!=="object"||!j.boards||typeof j.boards!=="object")Q.err="Your boards file ("+PATH()+") couldn\u2019t be read, so it was left as it is. Changes made now aren\u2019t saved.";else{Q.raw=txt;take(j)}}}
  else{Q.mode=(await idbOpen())?"idb":"mem";if(Q.mode==="idb"){const st=await idbDo("kv","readonly",x=>x.get("state"));if(st){try{take(JSON.parse(st))}catch(e){}}}}
  if(!Q.cur||!Q.boards[Q.cur]){const k=Object.keys(Q.boards);if(k.length)Q.cur=k[0];else newBoard("Board 1",true)}
  Q.ld=true;Q.loading=false;boardsUi();applyView();paint();noteUi()}
function save(){if(!Q.ld||Q.err||Q.mode==="mem")return;clearTimeout(Q.t);Q.t=setTimeout(write,400)}
async function write(){Q.t=0;if(Q.err)return;if(Q.busy){Q.again=true;return}Q.busy=true;
  const txt=JSON.stringify({app:"Market Desk",kind:"studies-boards",v:1,updated:new Date().toISOString(),cur:Q.cur,boards:Q.boards});
  try{if(Q.mode==="file"){const day=nyToday();
      if(Q.raw&&Q.bk!==day){const bp=full("studies/backups/boards-"+day+".json");if(!(await desk.fs.exists(bp))){await desk.fs.mkdir(full("studies/backups"),{recursive:true});await desk.fs.writeFile(bp,Q.raw)}Q.bk=day}
      await desk.fs.mkdir(full("studies"),{recursive:true});await desk.fs.writeFile(PATH(),txt);Q.raw=txt;Q.fail=0}
    else if(Q.mode==="idb")await idbDo("kv","readwrite",x=>x.put(txt,"state"))}
  catch(e){if(!Q.fail++)toast("Couldn\u2019t save the board ("+(e&&e.message||e)+"). Trying again.");setTimeout(save,5000)}
  Q.busy=false;if(Q.again){Q.again=false;save()}}
function flush(){if(Q.t){clearTimeout(Q.t);write()}}
addEventListener("visibilitychange",()=>{if(document.visibilityState==="hidden")flush()});
function noteUi(){if(!noteEl)return;noteEl.classList.toggle("err",!!Q.err);
  noteEl.textContent=Q.err||(Q.mode==="file"?"Saved by itself to "+PATH()+", with a daily copy in studies/backups":Q.mode==="idb"?"Saved by itself in this browser":Q.mode==="mem"?"This board isn\u2019t saved here. Open Market Desk on your Mac to keep it.":"")}
const say=t=>{if(noteEl&&!Q.err){noteEl.textContent=t;clearTimeout(say.t);say.t=setTimeout(noteUi,5000)}};
/* ---------- pictures ---------- */
function srcOf(k){if(!k)return null;
  if(k.startsWith("fs:")){const rel=k.slice(3);if(IMG[rel])return IMG[rel];loadImg(rel);return null}
  if(k.startsWith("blob:")){if(BL[k])return BL[k];if(Q.mode==="idb"&&!BL[k+"?"]){BL[k+"?"]=1;idbDo("blobs","readonly",x=>x.get(k.slice(5))).then(b=>{if(b){BL[k]=URL.createObjectURL(b);paint()}})}return null}
  return null}
async function addBlob(blob,at){if(!Q.ld)return;if(Q.err){toast("Your boards file couldn\u2019t be read, so nothing new is saved.");return}let src="",url="";
  if(Q.mode==="file"){const rel=await saveImage(blob,"studies/board",uid());if(!rel)return;src="fs:"+rel;url=IMG[rel]}
  else{const key=uid();if(Q.mode==="idb")await idbDo("blobs","readwrite",x=>x.put(blob,key));url=URL.createObjectURL(blob);src="blob:"+key;BL[src]=url}
  let nw=0,nh=0;try{const im=new Image();im.src=url;if(im.decode)await im.decode();nw=im.naturalWidth;nh=im.naturalHeight}catch(e){}
  const w=Math.min(640,nw||640),h=Math.round(w*((nh||400)/(nw||640)));push();const it={id:uid(),type:"img",x:Math.round(at.x-w/2),y:Math.round(at.y-h/2),w,h,src};
  B().items.push(it);Q.sel=new Set([it.id]);setTool("select");paint();save()}
function addChart(rel,cap,p){push();const w=620,h=Math.round(w*1100/1540);const it={id:uid(),type:"img",x:Math.round(p.x-w/2),y:Math.round(p.y-h/2),w,h,src:"fs:"+rel,cap};B().items.push(it);Q.sel=new Set([it.id]);paint();save()}
/* ---------- view ---------- */
function applyView(){const v=B().view;world.style.transform="translate("+v.x+"px,"+v.y+"px) scale("+v.z+")";vp.style.backgroundSize=(22*v.z)+"px "+(22*v.z)+"px";vp.style.backgroundPosition=v.x+"px "+v.y+"px";zl.textContent=Math.round(v.z*100)+"%";placeCtx()}
const toWorld=(x,y)=>{const v=B().view;return{x:(x-v.x)/v.z,y:(y-v.y)/v.z}};
function zoomAt(f,x,y){const v=B().view,nz=Math.max(.1,Math.min(4,v.z*f)),p=toWorld(x,y);v.z=nz;v.x=x-p.x*nz;v.y=y-p.y*nz;applyView();save()}
function fit(){const its=B().items;if(!its.length){Object.assign(B().view,{x:Math.round(vw()/2),y:Math.round(vh()/2),z:1});applyView();save();return}
  const bb=bounds(its),pad=80,z=Math.max(.1,Math.min(1.2,Math.min((vw()-2*pad)/(bb.w||1),(vh()-2*pad-50)/(bb.h||1))));
  Object.assign(B().view,{z,x:(vw()-bb.w*z)/2-bb.x*z,y:(vh()-bb.h*z)/2-bb.y*z-10});applyView();save()}
function bounds(its){let x1=Infinity,y1=Infinity,x2=-Infinity,y2=-Infinity;for(const it of its){const b=box(it);x1=Math.min(x1,b.x);y1=Math.min(y1,b.y);x2=Math.max(x2,b.x+b.w);y2=Math.max(y2,b.y+b.h)}return{x:x1,y:y1,w:x2-x1,h:y2-y1}}
function box(it){if(it.type==="pen"||it.type==="arrow"){const P=it.type==="arrow"?arrowPts(it):it.pts;let x1=Infinity,y1=Infinity,x2=-Infinity,y2=-Infinity;for(const [x,y] of P){x1=Math.min(x1,x);y1=Math.min(y1,y);x2=Math.max(x2,x);y2=Math.max(y2,y)}return{x:x1,y:y1,w:x2-x1,h:y2-y1}}return{x:it.x,y:it.y,w:it.w,h:it.h}}
const byId=id=>B().items.find(i=>i.id===id);
/* arrows stay on the cards they join */
function edge(it,tx,ty){const cx=it.x+it.w/2,cy=it.y+it.h/2,dx=tx-cx,dy=ty-cy;if(!dx&&!dy)return[cx,cy];const s=Math.min(Math.abs((it.w/2+6)/(dx||1e-9)),Math.abs((it.h/2+6)/(dy||1e-9)));return[cx+dx*s,cy+dy*s]}
function arrowPts(a){let p1=a.pts[0],p2=a.pts[1];const A=a.from&&byId(a.from),Z=a.to&&byId(a.to),c=it=>[it.x+it.w/2,it.y+it.h/2];
  if(A&&Z){p1=edge(A,...c(Z));p2=edge(Z,...c(A))}else if(A)p1=edge(A,...p2);else if(Z)p2=edge(Z,...p1);return[p1,p2]}
/* ---------- drawing ---------- */
const col=c=>c||"currentColor",f1=n=>Math.round(n*10)/10;
function paint(){if(!R||!B())return;const b=B();for(const el of [...world.querySelectorAll(".it")])if(!byId(el.dataset.id))el.remove();let svg="";
  b.items.forEach((it,i)=>{if(it.type==="pen"||it.type==="arrow"){const sel=Q.sel.has(it.id),c=col(it.color);
      if(it.type==="pen"){if(!Array.isArray(it.pts)||!it.pts.length)return;const d="M"+it.pts.map(p=>p[0]+" "+p[1]).join(" L");
        if(sel)svg+='<path d="'+d+'" style="stroke:var(--acc);opacity:.45" stroke-width="'+((it.wd||3)+6)+'" fill="none" stroke-linecap="round" stroke-linejoin="round"/>';
        svg+='<path d="'+d+'" stroke="'+c+'" stroke-width="'+(it.wd||3)+'" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path class="hit" data-id="'+esc(it.id)+'" d="'+d+'" stroke="transparent" stroke-width="14" fill="none"/>'}
      else{const [p1,p2]=arrowPts(it),ang=Math.atan2(p2[1]-p1[1],p2[0]-p1[0]),L=14,h1=[f1(p2[0]-L*Math.cos(ang-.45)),f1(p2[1]-L*Math.sin(ang-.45))],h2=[f1(p2[0]-L*Math.cos(ang+.45)),f1(p2[1]-L*Math.sin(ang+.45))],q1=[f1(p1[0]),f1(p1[1])],q2=[f1(p2[0]),f1(p2[1])];
        if(sel)svg+='<line x1="'+q1[0]+'" y1="'+q1[1]+'" x2="'+q2[0]+'" y2="'+q2[1]+'" style="stroke:var(--acc);opacity:.45" stroke-width="9" stroke-linecap="round"/>';
        svg+='<line x1="'+q1[0]+'" y1="'+q1[1]+'" x2="'+q2[0]+'" y2="'+q2[1]+'" stroke="'+c+'" stroke-width="3" stroke-linecap="round"/><path d="M'+h1+' L'+q2+' L'+h2+'" stroke="'+c+'" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'+
          '<line class="hit" data-id="'+esc(it.id)+'" x1="'+q1[0]+'" y1="'+q1[1]+'" x2="'+q2[0]+'" y2="'+q2[1]+'" stroke="transparent" stroke-width="16"/>'}
      return}
    let el=world.querySelector('.it[data-id="'+CSS.escape(it.id)+'"]');
    if(!el){el=document.createElement("div");el.className="it "+it.type;el.dataset.id=it.id;
      el.innerHTML=it.type==="img"?'<img alt="" hidden><span class="ph"></span><span class="cap" hidden></span><span class="hdl"></span>':'<div class="tx"></div><span class="hdl"></span>';world.appendChild(el)}
    el.style.cssText="left:"+it.x+"px;top:"+it.y+"px;width:"+it.w+"px;height:"+it.h+"px;z-index:"+(i+1)+";";
    el.classList.toggle("selected",Q.sel.has(it.id));
    if(it.type==="img"){const s=srcOf(it.src),im=el.querySelector("img"),ph=el.querySelector(".ph"),rel=String(it.src||"").startsWith("fs:")?it.src.slice(3):"";
      if(rel){im.dataset.rel=rel;ph.dataset.ph=rel}
      if(s){if(im.getAttribute("src")!==s)im.src=s;im.hidden=false;ph.hidden=true}else{im.hidden=true;ph.hidden=false;if(!ph.textContent)ph.textContent=rel&&!fsOn?"Open Market Desk on your Mac to see this chart":"Loading\u2026"}
      const cap=el.querySelector(".cap");cap.textContent=it.cap||"";cap.hidden=!it.cap}
    else{const tx=el.querySelector(".tx");if(tx.getAttribute("contenteditable")!=="true")tx.textContent=it.text||"";
      if(it.type==="sticky")el.style.background=it.color||STK[0];if(it.type==="text"||it.type==="shape")el.style.color=it.color||"";if(it.type==="shape")el.classList.toggle("ellipse",it.shape==="ellipse")}});
  ink.innerHTML=svg+(Q.drag&&Q.drag.preview||"");
  hint.hidden=!!b.items.length||!!Q.drag;$r('[data-sb="undo"]').disabled=!Q.undo.length;$r('[data-sb="redo"]').disabled=!Q.redo.length;placeCtx()}
/* ---------- selection bar ---------- */
function placeCtx(){const its=[...Q.sel].map(byId).filter(Boolean);if(!its.length||Q.drag&&Q.drag.moved){ctxEl.style.display="none";return}
  const bb=bounds(its),v=B().view,x=bb.x*v.z+v.x+bb.w*v.z/2,y=bb.y*v.z+v.y,t=its[0].type,cols=t==="sticky"?STK:INK,cur=its[0].color||"";
  ctxEl.innerHTML=(its.every(i=>i.type!=="img")&&its.every(i=>(i.type==="sticky")===(t==="sticky"))?cols.map(c=>'<button class="sw" type="button" data-col="'+c+'" style="background:'+(c||"var(--ink)")+'" aria-label="Colour" aria-pressed="'+(cur===c)+'"></button>').join("")+'<span class="sep"></span>':"")+
    [["front","Bring to front"],["back","Send to back"],["dup","Duplicate (\u2318D)"],["del","Delete"]].map(([k,tt])=>'<button class="tb" type="button" data-cx="'+k+'" title="'+tt+'" aria-label="'+tt+'">'+ic(IC[k])+'</button>').join("");
  ctxEl.style.display="flex";const w=ctxEl.offsetWidth||260;ctxEl.style.left=Math.max(8,Math.min(vw()-w-8,x-w/2))+"px";ctxEl.style.top=Math.max(54,y-56)+"px"}
function delSel(){const ids=Q.sel;B().items=B().items.filter(i=>!ids.has(i.id)&&!(i.type==="arrow"&&(ids.has(i.from)||ids.has(i.to))));Q.sel=new Set()}
function dupSel(){const n=[];for(const id of Q.sel){const it=byId(id);if(!it)continue;const c=JSON.parse(JSON.stringify(it));c.id=uid();if(c.pts)c.pts=c.pts.map(p=>[p[0]+30,p[1]+30]);else{c.x+=30;c.y+=30}delete c.from;delete c.to;n.push(c)}B().items.push(...n);Q.sel=new Set(n.map(i=>i.id))}
/* ---------- undo ---------- */
function push(){Q.undo.push(JSON.stringify(B().items));if(Q.undo.length>100)Q.undo.shift();Q.redo=[]}
function undo(){if(!Q.undo.length)return;Q.redo.push(JSON.stringify(B().items));B().items=JSON.parse(Q.undo.pop());Q.sel=new Set();paint();save()}
function redo(){if(!Q.redo.length)return;Q.undo.push(JSON.stringify(B().items));B().items=JSON.parse(Q.redo.pop());Q.sel=new Set();paint();save()}
/* ---------- tools ---------- */
function setTool(t){Q.tool=t;R.querySelectorAll("[data-tool]").forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.tool===t)));vp.className="vp"+(t==="hand"?" pan":/pen|arrow|sticky|text|rect|ellipse/.test(t)?" draw":"")}
function create(type,p){push();let it;
  if(type==="sticky")it={id:uid(),type,x:Math.round(p.x-110),y:Math.round(p.y-90),w:220,h:180,text:"",color:STK[0]};
  else if(type==="text")it={id:uid(),type,x:Math.round(p.x-10),y:Math.round(p.y-18),w:320,h:40,text:"",color:""};
  else it={id:uid(),type:"shape",shape:type,x:Math.round(p.x-90),y:Math.round(p.y-60),w:180,h:120,text:"",color:INK[1]};
  B().items.push(it);Q.sel=new Set([it.id]);setTool("select");paint();setTimeout(()=>edit(it.id),30);save();return it}
function edit(id){const el=world.querySelector('.it[data-id="'+CSS.escape(id)+'"] .tx'),it=byId(id);if(!el||!it||it.type==="img")return;el.setAttribute("contenteditable","true");el.focus();
  try{const r=document.createRange();r.selectNodeContents(el);r.collapse(false);const s=getSelection();s.removeAllRanges();s.addRange(r)}catch(e){}
  el.onblur=()=>{el.setAttribute("contenteditable","false");const t=(el.innerText!=null?el.innerText:el.textContent).replace(/\n$/,"");
    if(t!==(it.text||"")){push();it.text=t;save()}
    if(it.type==="text"){it.h=Math.max(40,(el.scrollHeight||36)+4);if(!t){B().items=B().items.filter(i=>i!==it);Q.sel.delete(it.id);save()}}paint()}}
/* ---------- pointer ---------- */
const hitItem=t=>{const el=t&&t.closest&&(t.closest(".it")||t.closest(".hit"));return el&&R.contains(el)?el.dataset.id:null};
function down(e){if(e.target.closest('[contenteditable="true"]'))return;if(e.button===1||e.button===2)return;if(!Q.ld)return;
  try{vp.setPointerCapture(e.pointerId)}catch(x){}const l=loc(e),p=toWorld(l.x,l.y),id=hitItem(e.target);
  const ae=document.activeElement;if(ae&&ae!==document.body&&R.contains(ae)&&ae.blur)ae.blur();
  if(Q.tool==="hand"||Q.space){Q.drag={k:"pan",sx:l.x,sy:l.y,vx:B().view.x,vy:B().view.y};vp.classList.add("panning");return}
  if(Q.tool==="pen"){Q.drag={k:"pen",pts:[[f1(p.x),f1(p.y)]]};return}
  if(Q.tool==="arrow"){const it=id&&byId(id);Q.drag={k:"arrow",from:it&&it.type!=="arrow"&&it.type!=="pen"?id:null,p1:[f1(p.x),f1(p.y)],p2:[f1(p.x),f1(p.y)]};return}
  if(/sticky|text|rect|ellipse/.test(Q.tool)){e.preventDefault();create(Q.tool,p);return}
  if(id){const it=byId(id);if(!it)return;if(e.target.classList.contains("hdl")){Q.drag={k:"resize",id,sx:p.x,sy:p.y,w:it.w,h:it.h,ar:it.type==="img"?it.h/it.w:0,snap:JSON.stringify(B().items),moved:false};return}
    if(e.shiftKey){Q.sel.has(id)?Q.sel.delete(id):Q.sel.add(id)}else if(!Q.sel.has(id))Q.sel=new Set([id]);
    const orig={};for(const sid of Q.sel){const s=byId(sid);if(s)orig[sid]=s.pts?{pts:s.pts.map(q=>[...q])}:{x:s.x,y:s.y}}
    Q.drag={k:"move",sx:p.x,sy:p.y,orig,moved:false,snap:JSON.stringify(B().items)};paint();return}
  Q.sel=new Set();paint();
  if(e.shiftKey){Q.drag={k:"marq",sx:l.x,sy:l.y};return}
  Q.drag={k:"pan",sx:l.x,sy:l.y,vx:B().view.x,vy:B().view.y};vp.classList.add("panning")}
let raf=0,lastMove=null;
function move(e){if(!Q.drag)return;lastMove=e;if(!raf)raf=requestAnimationFrame(()=>{raf=0;if(lastMove)moveNow(lastMove)})}
function moveNow(e){const d=Q.drag;if(!d)return;const l=loc(e),p=toWorld(l.x,l.y);
  if(d.k==="pan"){B().view.x=d.vx+l.x-d.sx;B().view.y=d.vy+l.y-d.sy;d.moved=true;applyView();return}
  if(d.k==="move"){const dx=p.x-d.sx,dy=p.y-d.sy;if(!d.moved&&Math.hypot(dx,dy)*B().view.z<3)return;d.moved=true;
    for(const id in d.orig){const it=byId(id),o=d.orig[id];if(!it)continue;if(o.pts)it.pts=o.pts.map(q=>[f1(q[0]+dx),f1(q[1]+dy)]);else{it.x=Math.round(o.x+dx);it.y=Math.round(o.y+dy)}}paint();return}
  if(d.k==="resize"){const it=byId(d.id);if(!it)return;d.moved=true;it.w=Math.round(Math.max(40,d.w+p.x-d.sx));it.h=Math.round(d.ar?it.w*d.ar:Math.max(30,d.h+p.y-d.sy));paint();return}
  if(d.k==="pen"){const q=d.pts[d.pts.length-1];if(Math.hypot(p.x-q[0],p.y-q[1])<1.5)return;d.pts.push([f1(p.x),f1(p.y)]);d.preview='<path d="M'+d.pts.map(q=>q.join(" ")).join(" L")+'" stroke="currentColor" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>';paint();return}
  if(d.k==="arrow"){d.p2=[f1(p.x),f1(p.y)];d.preview='<line x1="'+d.p1[0]+'" y1="'+d.p1[1]+'" x2="'+d.p2[0]+'" y2="'+d.p2[1]+'" style="stroke:var(--acc)" stroke-width="3" stroke-dasharray="6 5"/>';paint();return}
  if(d.k==="marq"){marq.style.display="block";marq.style.left=Math.min(d.sx,l.x)+"px";marq.style.top=Math.min(d.sy,l.y)+"px";marq.style.width=Math.abs(l.x-d.sx)+"px";marq.style.height=Math.abs(l.y-d.sy)+"px"}}
function up(e){if(lastMove&&Q.drag){cancelAnimationFrame(raf);raf=0;moveNow(lastMove)}lastMove=null;const d=Q.drag;Q.drag=null;vp.classList.remove("panning");if(!d)return;const l=loc(e);
  if(d.k==="pan"&&d.moved)save();
  if((d.k==="move"||d.k==="resize")&&d.moved){Q.undo.push(d.snap);if(Q.undo.length>100)Q.undo.shift();Q.redo=[];save()}
  if(d.k==="pen"&&d.pts.length>1){push();B().items.push({id:uid(),type:"pen",pts:d.pts,color:"",wd:3});save()}
  if(d.k==="arrow"&&Math.hypot(d.p2[0]-d.p1[0],d.p2[1]-d.p1[1])>12){const tid=hitItem(document.elementFromPoint?document.elementFromPoint(e.clientX,e.clientY):null),t=tid&&byId(tid);push();
    const a={id:uid(),type:"arrow",pts:[d.p1,d.p2],from:d.from,to:t&&t.type!=="arrow"&&t.type!=="pen"&&tid!==d.from?tid:null,color:""};B().items.push(a);Q.sel=new Set([a.id]);setTool("select");save()}
  if(d.k==="marq"){marq.style.display="none";const a=toWorld(Math.min(d.sx,l.x),Math.min(d.sy,l.y)),z=toWorld(Math.max(d.sx,l.x),Math.max(d.sy,l.y));
    Q.sel=new Set(B().items.filter(it=>{const b=box(it);return b.x>=a.x&&b.y>=a.y&&b.x+b.w<=z.x&&b.y+b.h<=z.y}).map(i=>i.id))}
  paint()}
function key(e){if(S.view!=="study"||!R||!Q.ld)return;const t=e.target||{},typing=/INPUT|SELECT|TEXTAREA/.test(t.tagName||"")||!!t.isContentEditable;
  if(t.nodeType===1&&typeof aiEl!=="undefined"&&aiEl&&aiEl.contains(t))return;
  if(e.key==="Escape"){if(typing&&R.contains(t)){t.blur();return}if(Q.drawer){Q.drawer=false;drawerUi();return}if(Q.sel.size||Q.tool!=="select"){Q.sel=new Set();setTool("select");paint()}return}
  if(typing)return;const m=e.metaKey||e.ctrlKey,k=(e.key||"").toLowerCase();
  if(m&&k==="z"){e.preventDefault();e.shiftKey?redo():undo();return}
  if(m&&k==="y"){e.preventDefault();redo();return}
  if(m&&k==="d"){e.preventDefault();if(Q.sel.size){push();dupSel();paint();save()}return}
  if(m&&k==="a"){e.preventDefault();Q.sel=new Set(B().items.map(i=>i.id));paint();return}
  if(e.shiftKey&&(e.key==="!"||e.code==="Digit1")){e.preventDefault();fit();return}
  if((e.key==="Delete"||e.key==="Backspace")&&Q.sel.size){e.preventDefault();push();delSel();paint();save();return}
  if(e.key===" "){e.preventDefault();if(!Q.space){Q.space=true;vp.classList.add("pan")}return}
  if(e.key==="Enter"&&Q.sel.size===1){e.preventDefault();edit([...Q.sel][0]);return}
  if(m||e.altKey)return;const tool={v:"select",h:"hand",s:"sticky",t:"text",r:"rect",o:"ellipse",a:"arrow",p:"pen"}[k];if(tool){e.preventDefault();setTool(tool)}}
/* ---------- boards ---------- */
function newBoard(name,quiet){const id="b"+uid();Q.boards[id]={id,name,items:[],view:{x:Math.round(vw()/2),y:Math.round(vh()/2),z:1}};Q.cur=id;Q.undo=[];Q.redo=[];Q.sel=new Set();if(!quiet)save();return id}
function boardsUi(){const L=Object.values(Q.boards);
  bsel.innerHTML=L.map(b=>'<option value="'+esc(b.id)+'"'+(b.id===Q.cur?" selected":"")+'>'+esc(b.name)+'</option>').join("")+'<option value="__new">+ New board</option><option value="__ren">Rename\u2026</option>'+(L.length>1?'<option value="__del">Delete this board\u2026</option>':"");
  const old=tl.querySelector(".ask");if(old)old.remove();
  if(Q.ask){const a=document.createElement("span");a.className="ask";a.innerHTML='Delete \u201c'+esc(B().name)+'\u201d? <button type="button" class="pill pri" data-sb="delyes">Delete</button><button type="button" class="pill" data-sb="delno">Keep</button>';tl.appendChild(a)}}
function switchTo(id){Q.cur=id;Q.undo=[];Q.redo=[];Q.sel=new Set();Q.ask=false;world.querySelectorAll(".it").forEach(x=>x.remove());boardsUi();applyView();paint();save()}
function onBoard(e){const v=e.target.value;
  if(v==="__new"){newBoard("Board "+(Object.keys(Q.boards).length+1));world.querySelectorAll(".it").forEach(x=>x.remove());boardsUi();applyView();paint();return}
  if(v==="__ren"){boardsUi();const n=document.createElement("input");n.className="pill";n.value=B().name;n.setAttribute("aria-label","Board name");bsel.hidden=true;tl.insertBefore(n,bsel);n.focus();n.select&&n.select();
    let gone=false;const done=keep=>{if(gone)return;gone=true;if(keep&&n.value.trim()){B().name=n.value.trim().slice(0,80);save()}n.remove();bsel.hidden=false;boardsUi()};
    n.onblur=()=>done(true);n.onkeydown=k=>{if(k.key==="Enter"){k.preventDefault();done(true)}if(k.key==="Escape"){k.preventDefault();done(false)}};return}
  if(v==="__del"){Q.ask=true;boardsUi();return}
  switchTo(v)}
/* ---------- the week drawer: his own week plan and chart packs ---------- */
const weeks=()=>[...new Set(Object.keys(S.weeks||{}).concat([S.ws,weekOf(nyToday())]).filter(Boolean))].sort().reverse().slice(0,26);
const pl=(ws,a)=>((plans(ws)||{})[a])||{};
function planText(ws,a){const P=pl(ws,a),bias=P.bias==="long"?"LONG":P.bias==="short"?"SHORT":P.bias==="wait"?"NO BIAS":"";if(!bias&&!(P.levels||"").trim()&&!(P.plan||"").trim())return"";
  return[a+(bias?" \u00b7 "+bias:""),(P.levels||"").trim(),(P.plan||"").trim().slice(0,600)].filter(Boolean).join("\n\n")}
async function relsFor(ws,a){const out=[];
  if(fileMode())for(const [cap,rel] of packOf(ws,a)){if(/^Monthly/.test(cap))continue;if(!(rel in Q.ex)){try{Q.ex[rel]=await desk.fs.exists(full(rel))}catch(e){Q.ex[rel]=false}}if(Q.ex[rel])out.push([cap,rel])}
  (pl(ws,a).charts||[]).forEach((rel,i)=>{if(typeof rel==="string")out.push(["Your chart "+(i+1),rel])});return out}
let drN=0;
async function drawerUi(){const btn=$r('[data-sb="drawer"]');btn.setAttribute("aria-expanded",String(Q.drawer));drw.classList.toggle("on",Q.drawer);if(!Q.drawer)return;
  const W=weeks();if(!Q.wk||W.indexOf(Q.wk)<0)Q.wk=S.ws&&W.indexOf(S.ws)>=0?S.ws:W[0];const ws=Q.wk,A=assets();if(!Q.a||A.indexOf(Q.a)<0)Q.a=A.find(a=>pl(ws,a).bias)||A[0];
  const a=Q.a,pt=planText(ws,a),n=++drN;
  drw.innerHTML='<div class="dh"><b>Your week</b><button type="button" class="tb" data-dw="close" title="Close" aria-label="Close">'+ic(IC.close)+'</button></div>'+
    '<select class="pill" data-dw="wk" aria-label="Week">'+W.map(w=>'<option value="'+esc(w)+'"'+(w===ws?" selected":"")+'>Week of '+esc(label(w))+'</option>').join("")+'</select>'+
    '<button type="button" class="pill pri" data-dw="lay">Lay out this week on the board</button>'+
    '<div class="chips">'+A.map(x=>{const b=pl(ws,x).bias;return'<button type="button" class="chip" data-dw="a" data-a="'+esc(x)+'" aria-pressed="'+(x===a)+'"><i class="'+(b==="long"||b==="short"?b:"")+'"></i>'+esc(x)+'</button>'}).join("")+'</div>'+
    '<div data-dw="th"><p class="mut">Looking for '+esc(a)+'\u2019s charts\u2026</p></div>'+
    (pt?'<p class="pt">'+esc(pt)+'</p><button type="button" class="pill" data-dw="plan">Add the plan as a sticky note</button>':'<p class="mut">No plan for '+esc(a)+' that week.</p>');
  const F=await relsFor(ws,a);if(n!==drN||!Q.drawer)return;const th=drw.querySelector('[data-dw="th"]');if(!th)return;
  th.innerHTML=F.length?'<p class="mut">Drag a chart onto the board, or click to add it.</p><div class="th">'+F.map(([cap,rel],i)=>{const s=IMG[rel];if(!s)loadImg(rel);return'<button type="button" class="thumb" draggable="true" data-dw="ch" data-i="'+i+'"><img alt="" data-rel="'+esc(rel)+'"'+(s?' src="'+s+'"':" hidden")+'><span class="ph" data-ph="'+esc(rel)+'"'+(s?" hidden":"")+'>Loading\u2026</span><span>'+esc(cap)+'</span></button>'}).join("")+'</div>':
    '<p class="mut">'+(fileMode()?"No charts for "+esc(a)+" that week.":"Charts are on your Mac. Open Market Desk there to add them.")+'</p>';
  th._f=F}
async function layWeek(){const ws=Q.wk,rows=[];for(const a of assets()){const pt=planText(ws,a),F=await relsFor(ws,a);if(pt||F.length)rows.push([a,pt,F.slice(0,2)])}
  if(!rows.length){say("Nothing planned for the week of "+label(ws)+" yet.");return}
  const rank=a=>{const b=pl(ws,a).bias;return b==="long"||b==="short"?0:1};rows.sort((x,y)=>rank(x[0])-rank(y[0])||x[0].localeCompare(y[0]));
  push();const its=B().items,b0=its.length?bounds(its):null;let y=b0?Math.round(b0.y+b0.h+120):0;const x0=b0?Math.round(b0.x):0,w=560,h=Math.round(w*1100/1540);
  its.push({id:uid(),type:"text",x:x0,y,w:700,h:44,text:"Week of "+label(ws),color:""});y+=80;
  for(const [a,pt,F] of rows){const b=pl(ws,a).bias;let x=x0;
    its.push({id:uid(),type:"sticky",x,y,w:280,h:Math.max(h,240),text:pt||a+"\n\nNo plan for this week yet.",color:b==="long"?STK[1]:b==="short"?STK[3]:STK[0]});x+=310;
    for(const [cap,rel] of F){its.push({id:uid(),type:"img",x,y,w,h,src:"fs:"+rel,cap:a+" \u00b7 "+cap});x+=w+30}y+=Math.max(h,240)+60}
  Q.sel=new Set();Q.drawer=false;drawerUi();paint();fit();save()}
function addPlan(){const t=planText(Q.wk,Q.a);if(!t)return;const v=toWorld(vw()/2-80,vh()/2),b=pl(Q.wk,Q.a).bias;push();
  const it={id:uid(),type:"sticky",x:Math.round(v.x-150),y:Math.round(v.y-130),w:300,h:260,text:t,color:b==="long"?STK[1]:b==="short"?STK[3]:STK[0]};B().items.push(it);Q.sel=new Set([it.id]);paint();save()}
/* ---------- wiring ---------- */
function wire(){
  vp.addEventListener("pointerdown",down);vp.addEventListener("pointermove",move);vp.addEventListener("pointerup",up);vp.addEventListener("pointercancel",up);
  vp.addEventListener("dblclick",e=>{if(!Q.ld)return;const id=hitItem(e.target);if(id){const it=byId(id);if(it&&it.type!=="img"&&it.type!=="pen"&&it.type!=="arrow")setTimeout(()=>edit(id),20)}else{const l=loc(e);create("sticky",toWorld(l.x,l.y))}});
  vp.addEventListener("wheel",e=>{if(!Q.ld)return;e.preventDefault();const l=loc(e);if(e.ctrlKey||e.metaKey)zoomAt(Math.exp(-e.deltaY*.01),l.x,l.y);else{B().view.x-=e.deltaX;B().view.y-=e.deltaY;applyView();save()}},{passive:false});
  vp.addEventListener("dragover",e=>e.preventDefault());
  vp.addEventListener("drop",async e=>{e.preventDefault();if(!Q.ld)return;const l=loc(e),p=toWorld(l.x,l.y),j=e.dataTransfer&&e.dataTransfer.getData("text/x-md-board");
    if(j){try{const x=JSON.parse(j);addChart(x.rel,x.cap,p)}catch(err){}return}for(const f of (e.dataTransfer&&e.dataTransfer.files)||[])if(/^image\//.test(f.type))await addBlob(f,p)});
  R.querySelector(".bar").addEventListener("click",e=>{const b=e.target.closest("[data-tool]");if(b){setTool(b.dataset.tool);return}const s=e.target.closest("[data-sb]");if(!s)return;
    if(s.dataset.sb==="undo")undo();else if(s.dataset.sb==="redo")redo();else if(s.dataset.sb==="imgbtn")$r('[data-sb="file"]').click()});
  $r('[data-sb="file"]').addEventListener("change",async e=>{const c=toWorld(vw()/2,vh()/2);let k=0;for(const f of e.target.files||[]){await addBlob(f,{x:c.x+k*40,y:c.y+k*40});k++}e.target.value=""});
  $r('[data-sb="zin"]').onclick=()=>zoomAt(1.2,vw()/2,vh()/2);$r('[data-sb="zout"]').onclick=()=>zoomAt(1/1.2,vw()/2,vh()/2);$r('[data-sb="zfit"]').onclick=fit;
  ctxEl.addEventListener("pointerdown",e=>e.stopPropagation());
  ctxEl.addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;const its=[...Q.sel].map(byId).filter(Boolean);if(!its.length)return;push();
    if(b.dataset.col!=null)its.forEach(i=>i.color=b.dataset.col);else if(b.dataset.cx==="del")delSel();else if(b.dataset.cx==="dup")dupSel();
    else{const rest=B().items.filter(i=>!Q.sel.has(i.id));B().items=b.dataset.cx==="front"?rest.concat(its):its.concat(rest)}paint();save()});
  bsel.addEventListener("change",onBoard);
  tl.addEventListener("click",e=>{const b=e.target.closest("[data-sb]");if(!b)return;if(b.dataset.sb==="delno"){Q.ask=false;boardsUi()}
    if(b.dataset.sb==="delyes"){const id=Q.cur;delete Q.boards[id];Q.ask=false;switchTo(Object.keys(Q.boards)[0]||newBoard("Board 1"));say("Board deleted")}});
  $r('[data-sb="drawer"]').addEventListener("click",()=>{Q.drawer=!Q.drawer;drawerUi()});
  drw.addEventListener("click",e=>{const b=e.target.closest("[data-dw]");if(!b)return;const k=b.dataset.dw;
    if(k==="close"){Q.drawer=false;drawerUi()}else if(k==="a"){Q.a=b.dataset.a;drawerUi()}else if(k==="lay")layWeek();else if(k==="plan")addPlan();
    else if(k==="ch"){const th=drw.querySelector('[data-dw="th"]'),f=th&&th._f&&th._f[+b.dataset.i];if(f)addChart(f[1],Q.a+" \u00b7 "+f[0],toWorld(vw()/2-80,vh()/2))}});
  drw.addEventListener("change",e=>{if(e.target.dataset.dw==="wk"){Q.wk=e.target.value;Q.a="";drawerUi()}});
  drw.addEventListener("dragstart",e=>{const b=e.target.closest&&e.target.closest('[data-dw="ch"]');if(!b)return;const th=drw.querySelector('[data-dw="th"]'),f=th&&th._f&&th._f[+b.dataset.i];if(f)e.dataTransfer.setData("text/x-md-board",JSON.stringify({rel:f[1],cap:Q.a+" \u00b7 "+f[0]}))});
  addEventListener("keydown",key);addEventListener("keyup",e=>{if(e.key===" "&&Q.space){Q.space=false;setTool(Q.tool)}});
  addEventListener("resize",()=>{if(R&&Q.ld)placeCtx()})}
function mount(){const el=$("studyEl");if(R&&el.contains(R)){if(!Q.ld)load();return}
  el.innerHTML="";R=document.createElement("div");R.className="sfb";R.innerHTML=HTML;el.appendChild(R);
  vp=$r('[data-sb="vp"]');world=$r('[data-sb="world"]');ink=$r('[data-sb="ink"]');ctxEl=$r('[data-sb="ctx"]');marq=$r('[data-sb="marq"]');noteEl=$r('[data-sb="note"]');zl=$r('[data-sb="zl"]');bsel=$r('[data-sb="boards"]');drw=$r('[data-sb="drw"]');hint=$r('[data-sb="hint"]');tl=$r('[data-sb="tl"]');
  wire();setTool("select");load()}
function leave(){if(!R)return;flush();Q.space=false;if(Q.drag){Q.drag=null;vp.classList.remove("panning")}}
async function paste(blob){if(!R||!Q.ld)return;await addBlob(blob,toWorld(vw()/2,vh()/2))}
return {mount,leave,paste,_q:Q,_create:(t,x,y)=>create(t,toWorld(x,y))};
})();
window.__mdSB=SB;/* for the jsdom checks (tests/jsdom/m34_board.js) */
/* END MARKET DESK M34 */

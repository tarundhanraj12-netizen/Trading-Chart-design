/* Preview only: stands in for Claude's storage and the Mac file access with sample data (preview-data.json).
   Nothing is saved: edits live in memory until the page reloads. */
(function(){
  try{if(!localStorage.getItem("sfpView"))localStorage.setItem("sfpView","plan")}catch(e){}
  const clone=v=>v===undefined?undefined:JSON.parse(JSON.stringify(v));
  let store={},files={};const subs=[],dirs=new Set();
  const ready=fetch("preview-data.json").then(r=>r.json()).then(j=>{store=j.db||{};files=j.files||{};
    // chart-pack images: a drawn placeholder per asset for the current week
    const c=document.createElement("canvas");c.width=320;c.height=200;const x=c.getContext("2d");
    x.fillStyle="#090E14";x.fillRect(0,0,320,200);x.strokeStyle="#12C99B";x.lineWidth=2;x.beginPath();
    [[20,150],[70,120],[110,135],[160,90],[210,105],[260,60],[300,70]].forEach(([a,b],i)=>i?x.lineTo(a,b):x.moveTo(a,b));x.stroke();
    x.fillStyle="#8B95A5";x.font="12px Inter,sans-serif";x.fillText("Sample chart",20,30);
    const png=c.toDataURL("image/png").split(",")[1];
    const ws="2026-12-14";(j.packAssets||[]).forEach(a=>{files["~/SFP Journal/2026/M2026-12/"+a+"-monthly.png"]={b64:png};
      ["chartpack-1-bias.png","chartpack-2-exec-1H.png","chartpack-3-exec-4H.png"].forEach(n=>{files["~/SFP Journal/2026/W"+ws+"/"+a+"/"+n]={b64:png}})})});
  const fire=()=>subs.slice().forEach(f=>{try{f()}catch(e){console.error(e)}});
  const colDocs=c=>Object.keys(store).filter(k=>k.slice(0,k.indexOf("/"))===c).sort().map(k=>({id:k.slice(k.indexOf("/")+1),exists:true,data:()=>clone(store[k])}));
  const sub=f=>{ready.then(()=>{subs.push(f);f()});return()=>{const i=subs.indexOf(f);if(i>=0)subs.splice(i,1)}};
  const db={doc:p=>({onSnapshot:cb=>sub(()=>cb({id:p.split("/")[1],exists:p in store,data:()=>clone(store[p])})),
      get:()=>ready.then(()=>({id:p.split("/")[1],exists:p in store,data:()=>clone(store[p])})),
      set:v=>ready.then(()=>{store[p]=clone(v);fire()}),
      update:v=>ready.then(()=>{store[p]=Object.assign(store[p]||{},clone(v));fire()}),
      delete:()=>ready.then(()=>{delete store[p];fire()})}),
    collection:c=>({onSnapshot:cb=>sub(()=>cb({docs:colDocs(c),size:colDocs(c).length}))})};
  const nf=p=>{const e=new Error("not_found");e.code="not_found";return e};
  const b64t=b=>{try{return atob(b)}catch(e){return""}};
  const desktop={fs:{
      readFile:(p,enc)=>ready.then(()=>{const v=files[p];if(v===undefined)throw nf(p);if(typeof v==="string")return enc==="base64"?btoa(unescape(encodeURIComponent(v))):v;return enc==="base64"?v.b64:b64t(v.b64)}),
      writeFile:(p,data)=>ready.then(()=>{files[p]=typeof data==="string"?data:{b64:""}}),
      exists:p=>ready.then(()=>p in files||dirs.has(p)),
      mkdir:p=>ready.then(()=>{dirs.add(p)})},
    permissions:{state:async()=>"granted",request:async()=>({"full-access":"granted"})},
    app:{dock:{setIcon:async()=>{}}},window:{setOptions:async()=>{}}};
  const api={use:n=>Promise.resolve(n==="db"?db:n==="desktop"?desktop:null)};
  window.mdPreview=api;
  // a small label so the preview is never mistaken for the real app
  const tag=()=>{if(document.getElementById("mdPrev"))return;const d=document.createElement("div");d.id="mdPrev";
    d.textContent="Preview · sample data · nothing is saved";
    d.style.cssText="position:fixed;right:10px;bottom:10px;z-index:9999;font:500 11.5px Inter,sans-serif;color:#F0A93B;background:#11171F;border:1px solid #232C39;border-radius:6px;padding:4px 8px;pointer-events:none";
    document.body.appendChild(d)};
  if(document.body)tag();else document.addEventListener("DOMContentLoaded",tag);
})();

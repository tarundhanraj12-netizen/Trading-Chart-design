/* Local mode: stands in for Claude's storage and desktop features, using server.py on this Mac. */
(function(){
  const post=(u,b)=>fetch(u,{method:"POST",headers:{"Content-Type":"application/json","X-SFP":"1"},body:JSON.stringify(b)}).then(async r=>{const j=await r.json().catch(()=>({}));if(!r.ok){const e=new Error(j.error||("HTTP "+r.status));e.code=r.status===404?"not_found":"failed";throw e}return j});
  const clone=v=>v===undefined?undefined:JSON.parse(JSON.stringify(v));
  let store=null;const subs=[];
  const ready=fetch("/api/data",{cache:"no-store"}).then(r=>r.json()).then(j=>{store=j||{}});
  const fire=()=>subs.forEach(f=>{try{f()}catch(e){console.error(e)}});
  /* 18 Dec 2026 (T-40): trades that server.py adds from cTrader while the app is open. Every 30 s only journal
     trades the app doesn't hold yet are taken from the server; nothing the app holds is replaced, and a trade
     deleted here isn't brought back. */
  const gone=new Set();
  const pull=()=>fetch("/api/data",{cache:"no-store"}).then(r=>r.json()).then(j=>{let n=0;for(const k in j||{}){if(k.indexOf("trades/")===0&&!(k in store)&&!gone.has(k)){store[k]=j[k];n++}}if(n)fire();return n}).catch(()=>0);
  ready.then(()=>setInterval(pull,30000),()=>{});
  const colDocs=c=>Object.keys(store).filter(k=>k.slice(0,k.indexOf("/"))===c).sort().map(k=>({id:k.slice(k.indexOf("/")+1),exists:true,data:()=>clone(store[k])}));
  const db={
    doc:p=>({
      onSnapshot:(cb,err)=>{const f=()=>cb({id:p.split("/")[1],exists:p in store,data:()=>clone(store[p])});ready.then(()=>{subs.push(f);f()},e=>err&&err({code:"unavailable"}));return()=>{const i=subs.indexOf(f);if(i>=0)subs.splice(i,1)}},
      get:()=>ready.then(()=>({id:p.split("/")[1],exists:p in store,data:()=>clone(store[p])})),
      set:v=>ready.then(()=>{store[p]=clone(v);fire();return post("/api/set",{path:p,data:store[p]})}),
      update:v=>ready.then(()=>{store[p]=Object.assign(store[p]||{},clone(v));fire();return post("/api/set",{path:p,data:store[p]})}),
      delete:()=>ready.then(()=>{gone.add(p);delete store[p];fire();return post("/api/delete",{path:p})})}),
    collection:c=>({onSnapshot:(cb,err)=>{const f=()=>cb({docs:colDocs(c),size:colDocs(c).length});ready.then(()=>{subs.push(f);f()},e=>err&&err({code:"unavailable"}));return()=>{const i=subs.indexOf(f);if(i>=0)subs.splice(i,1)}}})};
  const b64=u8=>{let s="";for(let i=0;i<u8.length;i+=32768)s+=String.fromCharCode.apply(null,u8.subarray(i,i+32768));return btoa(s)};
  const desktop={
    fs:{readFile:(p,enc)=>post("/api/fs/readFile",{path:p,enc:enc||"utf8"}).then(j=>j.data),
        writeFile:(p,data)=>post("/api/fs/writeFile",typeof data==="string"?{path:p,text:data}:{path:p,b64:b64(data instanceof Uint8Array?data:new Uint8Array(data))}).then(()=>undefined),
        exists:p=>post("/api/fs/exists",{path:p}).then(j=>!!j.exists),
        mkdir:p=>post("/api/fs/mkdir",{path:p}).then(()=>undefined)},
    permissions:{state:async()=>"granted",request:async()=>({"full-access":"granted"})},
    app:{dock:{setIcon:async()=>{}}},
    window:{setOptions:async()=>{}}};
  try{if(localStorage.getItem("sfpLocalInit")!=="1"){localStorage.setItem("sfpAiHide","1");localStorage.setItem("sfpLocalInit","1")}}catch(e){}
  window.claude={use:n=>Promise.resolve(n==="db"?db:n==="desktop"?desktop:null)};
  window.SFP_LOCAL=true;window.SFP_PULL=pull;
})();

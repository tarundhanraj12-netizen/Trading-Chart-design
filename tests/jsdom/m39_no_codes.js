// m39_no_codes.js <candidate.html>: M39 (T-53) no raw perp code ("HL:...") shows as text, title, aria-label or placeholder on any tab,
// with three perps kept (one on the chart), incl. a perp picked on Journal, Calendar and Week and the Chart asset menu; 0 page errors.
"use strict";
const fs=require("fs");const {open,sleep,suite}=require("./lite.js");const {ok,end}=suite("m39_no_codes");
const HTML=fs.readFileSync(process.argv[2],"utf8");
const INFO=JSON.stringify({"HL:xyz:XYZ100":["Nasdaq 100","NQ","Indices","xyz","XYZ100"],"HL:SOL":["SOL","SOL","Crypto","","SOL"],"HL:xyz:SILVER":["Silver","SI","Commodities","xyz","SILVER"]});
const NOW=Date.UTC(2026,11,15,8,10)/1000;function rows(step,n,px){const o=[];let t=Math.floor(NOW/step)*step-(n-1)*step;for(let i=0;i<n;i++){o.push([t,px,px+1,px-1,px+.5]);t+=step}return o}
const stub=w=>{w.fetch=u=>{u=String(u);const ans=(c,j)=>Promise.resolve({ok:c===200,status:c,json:async()=>j});if(u==="/api/perps/markets")return ans(200,{v:2,markets:[]});
 const D={dec:2,m1:rows(60,200,150),m5:rows(300,200,150),m15:rows(900,200,150),h1:rows(3600,100,150),h4:rows(14400,60,150),d1:rows(86400,40,150)};
 if(/chart\?/.test(u))return ans(200,Object.assign({v:2},D));const t={};for(const k of Object.keys(D))if(Array.isArray(D[k]))t[k]=D[k].slice(-3);return ans(200,{v:2,mid:150,tails:t})}};
const mut=st=>{const k=Object.keys(st).find(k=>/^weeks\//.test(k));};
(async()=>{const found=new Map();
for(const [view,sym] of [["exec","HL:SOL"],["exec","HL:xyz:XYZ100"],["exec","HL:xyz:SILVER"],["plan",""],["cal",""],["week",""],["review",""],["insights",""],["study",""]]){
  const P=await open(HTML,{view,ls:{sfpExSym:sym||"EURUSD",sfpPerps:'["HL:xyz:XYZ100","HL:SOL","HL:xyz:SILVER"]',sfpPerpsInfo:INFO},before:stub});await sleep(400);await P.settle();
  const scan=(tag)=>{for(const el of P.$$("body *")){for(const at of ["title","aria-label","placeholder"]){const v=el.getAttribute&&el.getAttribute(at);if(v&&/HL:/.test(v))found.set(view+" "+tag+" ["+at+"] "+v.slice(0,90),1)}
     for(const n of el.childNodes)if(n.nodeType===3&&el.tagName!=="SCRIPT"&&el.tagName!=="STYLE"&&/HL:/.test(n.textContent))found.set(view+" "+tag+" text: "+(el.className||el.tagName)+" :: "+n.textContent.trim().slice(0,90),1)}};
  scan(sym||"-");
  // click into each perp tile on Journal, each market on Calendar/Week, ask menus
  if(view==="week")for(const id of ["HL:SOL","HL:xyz:XYZ100"]){const b=P.$('[data-asset="'+id+'"]');if(b){await P.click(b);scan("sel "+id)}}
  if(view==="cal")for(const b of P.$$('[data-cx="asset"]').filter(b=>/HL:/.test(b.dataset.a))){await P.click(b);scan("pick "+b.dataset.a)}
  if(view==="plan")for(const b of P.$$('[data-wsel]').filter(b=>/HL:/.test(b.dataset.wsel))){await P.click(b);scan("sel "+b.dataset.wsel)}
  if(view==="exec"){const e=P.$('[data-act="exas"]');if(e){await P.click(e);scan("menu")}}
  if(P.errs.length)found.set(view+" ERRORS "+P.errs.join("|").slice(0,200),1);P.close()}
const L=[...found.keys()];ok(!L.some(k=>/ERRORS/.test(k)),"0 page errors",L.filter(k=>/ERRORS/.test(k)));ok(L.filter(k=>!/ERRORS/.test(k)).length===0,"no raw perp code on screen on any tab",L.slice(0,8));end()})();

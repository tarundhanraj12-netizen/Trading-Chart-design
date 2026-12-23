// m42_everywhere.js <candidate.html>: M42 (T-56) every market can be added from every tab.
//  A Week tab: a + on the Markets column opens the Add markets panel: every market in type groups, his own marked "In your list",
//    search by name or symbol, Escape clears the search then closes; adding a perp puts it in his list and on the Week tab's Markets
//  B Calendar: the same + and panel; a perp added there shows in the Calendar's Markets column and on the Chart tab's Markets card
//  C Journal: market tiles under type headers; "+ Add markets" opens the panel; "+ Your own symbol" still opens the symbol field
//  D Insights: the market filter in type groups (optgroups), perps included
//  E his list keeps at most 30 perps: Add is off and a note says so; removing one works
//  F no raw codes ("HL:") or company names in the panel; a click outside closes it; 0 page errors on every tab
// Prices are made up (the repository is public).
"use strict";
const fs=require("fs");const {open,suite,sleep}=require("./lite.js");
const APP=process.argv[2];if(!APP){console.error("usage: node m42_everywhere.js <candidate.html>");process.exit(2)}
const HTML=fs.readFileSync(APP,"utf8");const {ok,end}=suite("m42_everywhere");
const NOW=Date.UTC(2026,11,15,8,10)/1000;
const MK=[["BTC",95123,96000,9e8,1,"Crypto"],["ETH",3400.5,3300,5e8,1,"Crypto"],["SOL",210.25,200,3e8,2,"Crypto"],["DOGE",0.31234,0.3,2e8,5,"Crypto"],
  ["xyz:XYZ100",21010,20950,1e8,1,"Indices","Nasdaq 100","NQ"],["xyz:GOLD",3610,3600,9e7,1,"Commodities","Gold","GOLD"],["xyz:SILVER",41.2,40.8,5e7,2,"Commodities","Silver","SI"],
  ["xyz:NVDA",138.2,136,5e7,2,"Stocks and more","NVIDIA","NVDA"],["xyz:TSLA",412.5,405,4e7,2,"Stocks and more","Tesla","TSLA"]];
for(let i=0;i<30;i++)MK.push(["C"+i,1+i,1+i,1e5-i,2,"Crypto"]);
function rows(step,n,px){const out=[];let t=Math.floor(NOW/step)*step-(n-1)*step,p=px*0.97;for(let i=0;i<n;i++){const o=p,c=p*(1+((i*7919)%13-6)/2000);out.push([t,o,Math.max(o,c)*1.001,Math.min(o,c)*0.999,c]);p=c;t+=step}return out}
function stub(w){w.fetch=u=>{u=String(u);const ans=(code,j)=>Promise.resolve({ok:code===200,status:code,json:async()=>j,text:async()=>JSON.stringify(j)});
  if(u==="/api/perps/markets")return ans(200,{v:2,tradeify_missing:[],markets:MK.map(([c,px,prev,vol,dec,g,name,short],i)=>({id:"HL:"+c,coin:c,px,prev,chg:(px-prev)/prev*100,vol,dec,lev:20,group:g,dex:c.indexOf(":")>0?c.split(":")[0]:"",name:name||c,short:short||c,tradeify:i<6?i:undefined,find:(name||c).toLowerCase()}))});
  const m=u.match(/^\/api\/perps\/(chart|live)\?coin=([\w%:]+)$/);if(!m)return ans(404,{error:"not found"});const c=decodeURIComponent(m[2]),k=MK.find(x=>x[0]===c);if(!k)return ans(502,{error:"no such coin"});
  const D={dec:k[4],m1:rows(60,300,k[1]),m5:rows(300,300,k[1]),m15:rows(900,300,k[1]),h1:rows(3600,200,k[1]),h4:rows(14400,100,k[1]),d1:rows(86400,60,k[1])};
  if(m[1]==="chart")return ans(200,Object.assign({v:2,id:"HL:"+c,coin:c},D));const tails={};for(const tf of ["m1","m5","m15","h1","h4","d1"])tails[tf]=D[tf].slice(-2);return ans(200,{v:2,id:"HL:"+c,coin:c,mid:k[1],dec:k[4],tails})}}
async function page(view,ls){const P=await open(HTML,{view,ls:Object.assign({sfpExSym:"EURUSD",sfpExTf:"m15",sfpPerps:"[]"},ls||{}),before:stub});await sleep(300);await P.settle();return P}
const heads=P=>P.$$(".mpop .mpgh").map(e=>e.textContent);
const saved=P=>JSON.parse(P.w.localStorage.getItem("sfpPerps")||"null");
const panelOk=(P,tag)=>{const t=P.$(".mpop").textContent;ok(!/HL:/.test(t)&&!/yperliquid|radeify/i.test(t),tag+" no raw codes or company names in the panel",t.match(/HL:\S+|hyperliquid|tradeify/gi))};
async function openPanel(P,sel){const b=P.$(sel);if(!b)return false;await P.click(b);await sleep(100);await P.settle();return!!P.$(".mpop")}
async function add(P,id){const b=P.$('.mpop [data-mpadd="'+id+'"]');if(!b)return false;await P.click(b);await sleep(100);await P.settle();return true}
async function type(P,v){const i=P.$(".mpop [data-mpq]");i.value=v;await P.fire(i,"input",1)}
(async()=>{
  // A Week tab
  {const P=await page("plan");
    ok(await openPanel(P,'.wt-lc [data-mpopen]'),"A1 the Week tab's Markets column has a + that opens the Add markets panel");
    const d=P.$(".mpop");ok(d&&d.getAttribute("role")==="dialog"&&P.d.activeElement===P.$(".mpop [data-mpq]"),"A2 a dialog, with the search box focused");
    ok(JSON.stringify(heads(P))==='["Indices · 5","Commodities · 4","Crypto · 34","Forex · 6","More · 2"]',"A3 every market in type groups with counts (stocks outside his firm's list go under More, as in All perps)",heads(P));
    const mine=P.$$(".mpop .mpy").length;ok(mine===12,"A4 his 12 markets are marked In your list",mine);
    ok(P.$('.mpop [data-mpadd="HL:xyz:XYZ100"]')&&/Nasdaq 100/.test(P.$('.mpop [data-mpadd="HL:xyz:XYZ100"]').closest(".mpi").textContent),"A5 a perp row shows its name");
    panelOk(P,"A6");
    await type(P,"gold");ok(JSON.stringify(P.$$(".mpop .mpt b").map(e=>e.textContent))==='["XAUUSD","Gold"]',"A7 search: gold finds his XAUUSD and the gold perp",P.$$(".mpop .mpt b").map(e=>e.textContent));
    await type(P,"zzz");ok(/No market matches/.test(P.$(".mpop .mpb").textContent),"A8 a search with no match says so");
    await type(P,"nvidia");ok(await add(P,"HL:xyz:NVDA"),"A9 Add is there for the NVIDIA perp");
    ok(JSON.stringify(saved(P))==='["HL:xyz:NVDA"]',"A10 it is saved in his list",saved(P));
    ok(P.$('.mpop [data-mpadd="HL:xyz:NVDA"]').getAttribute("aria-pressed")==="true"&&P.$('.mpop [data-mpadd="HL:xyz:NVDA"]').textContent==="Added","A11 the row now reads Added and the panel stays open");
    ok(!!P.$('.wt-lc [data-wsel="HL:xyz:NVDA"]'),"A12 the Week tab's Markets column now lists it");
    const i=P.$(".mpop [data-mpq]");i.dispatchEvent(new P.w.KeyboardEvent("keydown",{key:"Escape",bubbles:true}));await P.settle(1);
    ok(P.$(".mpop")&&i.value==="","A13 Escape first clears the search");
    i.dispatchEvent(new P.w.KeyboardEvent("keydown",{key:"Escape",bubbles:true}));await P.settle(1);ok(!P.$(".mpop"),"A14 a second Escape closes the panel");
    ok(P.errs.length===0,"A15 0 page errors",P.errs);P.close()}
  // B Calendar
  {const P=await page("cal");
    ok(await openPanel(P,'.el-lc [data-mpopen]'),"B1 the Calendar's Markets column has the same +");
    panelOk(P,"B2");
    await add(P,"HL:DOGE");ok(JSON.stringify(saved(P))==='["HL:DOGE"]',"B3 DOGE is added",saved(P));
    ok(!!P.$('.el-lc [data-cx="asset"][data-a="HL:DOGE"]'),"B4 the Calendar's Markets column lists it");
    await P.click(P.$("#main"));await P.settle(1);ok(!P.$(".mpop"),"B5 a click outside the panel closes it");
    ok(P.errs.length===0,"B6 0 page errors",P.errs);P.close()}
  {const P=await page("exec",{sfpPerps:'["HL:DOGE"]'});
    ok(!!P.$('#side .wlc [data-exsym="HL:DOGE"]'),"B7 the Chart tab's Markets card has it too");ok(P.errs.length===0,"B8 0 page errors",P.errs);P.close()}
  // C Journal
  {const P=await page("week",{sfpPerps:'["HL:DOGE","HL:xyz:NVDA"]'});
    const H=P.$$('#main section[aria-label="Assets"] .mpgh').map(e=>e.textContent);
    ok(JSON.stringify(H)==='["Indices · 4","Commodities · 2","Crypto · 1","Stocks · 1","Forex · 6"]',"C1 the market tiles sit under type headers",H);
    ok(!!P.$('#main .tile[data-asset="HL:DOGE"]')&&!!P.$('#main .tile[data-asset="HL:xyz:NVDA"]'),"C2 the added perps have tiles");
    ok(await openPanel(P,'#main .addtile[data-mpopen]'),"C3 + Add markets opens the panel");panelOk(P,"C4");
    await add(P,"HL:DOGE");ok(JSON.stringify(saved(P))==='["HL:xyz:NVDA"]'&&!P.$('#main .tile[data-asset="HL:DOGE"]'),"C5 pressing Added again takes DOGE out of his list and off the Journal",saved(P));
    await P.click(P.$('#main .addtile[data-act="newasset"]'));await P.settle(1);ok(!!P.$("#newasset")&&!P.$(".mpop"),"C6 + Your own symbol still opens the symbol field");
    ok(P.errs.length===0,"C7 0 page errors",P.errs);P.close()}
  // D Insights
  {const P=await page("insights",{sfpPerps:'["HL:DOGE"]'});const s=P.$("select[data-fasset]");
    const G=s?[...s.querySelectorAll("optgroup")].map(g=>g.label+":"+g.children.length):[];
    ok(JSON.stringify(G)==='["Indices:4","Commodities:2","Crypto:1","Forex:6"]',"D1 the market filter is in type groups, perps included",G);
    ok(s&&s.options[0].value===""&&s.options[0].textContent==="All assets","D2 All assets stays first");
    ok(P.errs.length===0,"D3 0 page errors",P.errs);P.close()}
  // E 30 perps at most
  {const L=[];for(let i=0;i<30;i++)L.push("HL:C"+i);const P=await page("plan",{sfpPerps:JSON.stringify(L)});await openPanel(P,'.wt-lc [data-mpopen]');
    const b=P.$('.mpop [data-mpadd="HL:BTC"]');ok(b&&b.disabled&&/30 perps/.test(P.$(".mpop").textContent),"E1 with 30 perps saved, Add is off and a note says why");
    await add(P,"HL:C3");ok(saved(P).length===29&&!P.$('.mpop [data-mpadd="HL:BTC"]').disabled,"E2 removing one turns Add back on");
    ok(P.errs.length===0,"E3 0 page errors",P.errs);P.close()}
  end()})().catch(e=>{console.error(e);process.exit(1)});
